#!/usr/bin/env python3
"""Verify matching backticked model IDs in Markdown against two sources.

A made-up ID in a README is worse than a missing one: a developer copies it,
gets a 404, and leaves. This checker catches the matching cases, and runs in CI daily
alongside verify_claims.py.

An ID is accepted when it is either
  - listed on the anonymous public rate card (/api/pricing returns the `default`
    group only), or
  - registered in `paid-tier-ids.json` next to this script: sellable routes that
    live in vip/svip/coding-team/Visual-Team groups and therefore never appear
    on the public card. Without that registry, video and coding-team IDs would
    look invented. The registry is optional — a missing file just means only the
    public card is checked.

Rules:
  - Only IDs that LOOK like model IDs are checked (backslash-free lowercase
    strings inside backticks, matching known vendor prefixes).
  - Search-query cells (e.g. `deepseek v4 flash` with spaces) are ignored.
  - Any ID preceded by "no " / "not " / "There is no" is a deliberate
    negative statement and is ignored.
  - Family shorthand (`kling`, `qwen3.8`) is ignored via a whitelist.

Usage:
    python3 scripts/verify_model_ids.py --repo-root <root> [--catalog-json PATH]
Exit code 0 = checked mentions match. 1 = a checked ID is absent. 2 = no catalog data.
"""
import argparse
import json
import os
import re
import sys
import urllib.request
from datetime import datetime, timezone

ENDPOINT = "https://aiwave.live/api/pricing"
# Sellable IDs that are not on the anonymous public rate card (paid account
# groups). Kept next to this script so CI needs no extra checkout.
PAID_TIER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                              "paid-tier-ids.json")
PREFIXES = ("deepseek", "qwen", "kimi", "glm-", "kling-", "wan3", "doubao",
            "minimax", "claude-", "gpt-", "cohere/", "nvidia/", "step-",
            "xiaomi/", "happyhorse", "inclusionai/", "vidu")
# Family names / version shorthands used in prose, not exact model IDs.
WHITELIST = {"kling", "seedance", "hailuo", "wan", "qwen3.8", "qwen3.7",
             "glm", "deepseek", "kimi", "claude", "qwen", "minimax"}
# A row/line that explicitly says an ID does not exist is a deliberate
# negative statement ("There is no `qwen3-coder` ID on our card"), not a
# made-up ID. Check the whole line, not just the text before the token,
# because the phrase can sit in a later table column.
NEGATIVE = re.compile(r"\b(?:there\s+is\s+)?no\s+`?[a-z0-9._-]+`?\s+(?:id|model|route)\b|\bnot\s+on\s+(?:our|the)\s+(?:card|rate\s+card)\b", re.I)
NEGATIVE_SUFFIX = re.compile(
    r"\s+(?:(?:id|model|route)\s+)?(?:is\s+)?not\s+on\s+(?:our|the)\s+(?:rate\s+)?card\b",
    re.I,
)
IN_CODE = re.compile(r"`([^`\n]+)`")

SKIP_DIRS = {".git", "node_modules", "build", "dist", "__pycache__", "pkg", "secrets"}
SKIP_FILES = {"MODEL_REFERENCE.md", "verify_model_ids.py", "test_claims_tools.py",
              "catalog-claims.json", "CHANGELOG.md", "test_error_handlers.py",
              "test_aiwave_setup.py"}


def load_catalog(path):
    if path:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    req = urllib.request.Request(ENDPOINT, headers={"User-Agent": "aiwave-idcheck/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def load_paid_tier_ids(path=PAID_TIER_PATH):
    """Return every ID registered in the paid-tier table.

    The registry is optional: an absent, unreadable or malformed file yields an
    empty set so the checker still works against the public card alone. Only
    lists of non-empty strings are read; metadata keys are ignored.
    """
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return set()
    if not isinstance(data, dict):
        return set()
    ids = set()
    for value in data.values():
        if isinstance(value, list):
            ids.update(v for v in value if isinstance(v, str) and v)
    return ids


def looks_like_id(token):
    t = token.strip()
    if not t or " " in t or "/" in t and not t.startswith(("cohere/", "nvidia/", "xiaomi/", "inclusionai/")):
        return False
    if t in WHITELIST:
        return False
    return any(t.lower().startswith(p) for p in PREFIXES)


def is_negated_id(line, token_match):
    """Only exempt the ID named by a negative statement, not its whole line."""
    if any(m.start() <= token_match.start() and token_match.end() <= m.end()
           for m in NEGATIVE.finditer(line)):
        return True
    return bool(NEGATIVE_SUFFIX.match(line[token_match.end():]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo-root", default=os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")))
    ap.add_argument("--catalog-json", default=None)
    args = ap.parse_args()

    try:
        data = load_catalog(args.catalog_json)
    except Exception as e:
        print(f"ERROR: cannot load catalog: {e}", file=sys.stderr)
        return 2
    models = data.get("models") or data.get("data") or []
    if not models:
        print("ERROR: empty catalog — refusing to check against nothing.", file=sys.stderr)
        return 2
    public_ids = {(m.get("model_name") or m.get("id") or "") for m in models}
    paid_ids = load_paid_tier_ids()
    real = public_ids | paid_ids

    print(f"Model-ID verification — {datetime.now(timezone.utc):%Y-%m-%d %H:%M UTC}")
    print(f"Source: {args.catalog_json or ENDPOINT} ({len(public_ids)} live IDs)")
    print(f"Paid-tier registry: {len(paid_ids)} registered ID(s) from "
          f"{os.path.basename(PAID_TIER_PATH)}\n")

    bad, seen = [], 0
    for dirpath, dirnames, filenames in os.walk(args.repo_root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if not fn.endswith(".md") or fn in SKIP_FILES:
                continue
            path = os.path.join(dirpath, fn)
            text = open(path, encoding="utf-8", errors="ignore").read()
            rel = os.path.relpath(path, args.repo_root)
            for lineno, line in enumerate(text.splitlines(), 1):
                for m in IN_CODE.finditer(line):
                    token = m.group(1)
                    if not looks_like_id(token):
                        continue
                    seen += 1
                    if token in real:
                        continue
                    if is_negated_id(line, m):
                        continue  # deliberate "there is no `x` ID" statement
                    bad.append((rel, lineno, token, line.strip()[:96]))

    print(f"Checked {seen} model-ID mentions")
    print("-" * 76)
    if bad:
        print(f"RESULT: MISMATCH — {len(bad)} ID(s) not on the live card\n")
        for rel, lineno, token, snippet in bad:
            print(f"  {rel}:{lineno}  `{token}`")
            print(f"      > {snippet}")
        print("\nFix the ID (copy it from /api/pricing, or register a sellable")
        print("paid-tier route in scripts/paid-tier-ids.json), or mark it clearly as")
        print("a negative statement (\"there is no `x` ID\"). Never invent one.")
        return 1
    print("RESULT: CHECKED MODEL ID MENTIONS VERIFIED")
    return 0


if __name__ == "__main__":
    sys.exit(main())

