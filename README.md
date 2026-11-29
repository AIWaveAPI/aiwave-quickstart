# AIWave Quickstart

Call Chinese AI models through one OpenAI-compatible endpoint. The live catalog
currently lists **91 model IDs on sale** (all account groups), spanning
**10 Chinese families**, including **13 video IDs on sale**.
Catalog membership does not prove route health or access for your key; test the
exact operation you plan to use.

[![Models](https://img.shields.io/badge/model%20IDs-91-blue)](https://aiwave.live/models)
[![Video](https://img.shields.io/badge/video%20IDs-13-purple)](https://aiwave.live/models)
[![Docs](https://img.shields.io/badge/docs-quickstart-blue)](https://aiwave.live/docs/quickstart)

## 0. Which model ID should I use?

Model IDs are exact and case-sensitive. Vendors retire them without notice, so
confirm against the live public rate card instead of copying an ID from an old
blog post:

```bash
curl -s https://aiwave.live/api/pricing | python3 -c \
  "import sys,json; d=json.load(sys.stdin); ms=d['models'] if 'models' in d else d['data']; print('\n'.join(m['model_name'] for m in ms))"
```

Common searches and the exact IDs on our card (a lookup table, not a review):

| Searching for | Exact IDs currently on the card |
|---|---|
| `deepseek v4 flash` / `deepseek flash` | `deepseek-v4-flash`, `deepseek-flash`, `deepseek-v4.1-flash` |
| `deepseek v4 pro` | `deepseek-v4-pro` |
| `qwen3 coder` / Qwen coding | `qwen3.8-max`, `qwen3.8-27b`; coding-specific: `kimi-k2.7-code`, `kimi-k2.7-code-highspeed`. There is no `qwen3-coder` ID on our card. |
| `kimi k3` | `kimi-k3`, `kimi-k2.6` |
| `chinese embedding models` | `qwen3.7-text-embedding` |
| `kling` / `seedance` / `wan` video | `kling-v3`, `kling-video-o1`, `doubao-seedance-2-5-260628`, `wan3.0-video` |
| `chinese ai api pricing 2026` | [Dated USD rates](https://aiwave.live/pricing) · `python3 scripts/cost.py --compare <ids>` |

The scheduled checker covers selected catalog counts and tracked model IDs.
Confirm the current rate and account-group access on the live pricing page
before sending a paid request; the checker does not audit every number here.

## 1. Set your environment

Create your own key in the [AIWave console](https://aiwave.live/register). Load it into this shell without putting the key in command history:

**Bash**

```bash
read -r -s -p "AIWave API key: " AIWAVE_API_KEY; printf '\n'; export AIWAVE_API_KEY
export AIWAVE_BASE_URL="https://aiwave.live/v1"
export AIWAVE_MODEL="deepseek-v4-flash"
```

**Windows PowerShell 5.1 or 7**

```powershell
$secret = Read-Host "AIWave API key" -AsSecureString
$env:AIWAVE_API_KEY = [System.Net.NetworkCredential]::new("", $secret).Password
$env:AIWAVE_BASE_URL = "https://aiwave.live/v1"
$env:AIWAVE_MODEL = "deepseek-v4-flash"
Remove-Variable secret
```

The key lives in this process environment for the following examples. Do not commit or paste it into an issue. When finished, run `unset AIWAVE_API_KEY` in Bash or `Remove-Item Env:AIWAVE_API_KEY` in PowerShell.

## 2. Make the first request

### curl

```bash
curl "$AIWAVE_BASE_URL/chat/completions" \
  -H "Authorization: Bearer $AIWAVE_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{\"model\":\"$AIWAVE_MODEL\",\"messages\":[{\"role\":\"user\",\"content\":\"Say hello in one sentence.\"}],\"max_tokens\":64}"
```

### Windows PowerShell

```powershell
$body = @{ model = $env:AIWAVE_MODEL; messages = @(@{ role = "user"; content = "Say hello in one sentence." }); max_tokens = 64 } | ConvertTo-Json -Depth 4
Invoke-RestMethod -Uri "$env:AIWAVE_BASE_URL/chat/completions" -Method Post -Headers @{ Authorization = "Bearer $env:AIWAVE_API_KEY" } -ContentType "application/json; charset=utf-8" -Body $body
```

### Python

```bash
python -m pip install openai
python examples/python.py
```

### Node.js

```bash
npm install openai
node examples/node.mjs
```

## 3. Choose a model

Use the public model list at [aiwave.live/models](https://aiwave.live/models)
and the dated rate card at [aiwave.live/pricing](https://aiwave.live/pricing).
Model IDs are explicit. Reuse the chat request shape only after checking that
the selected route supports that endpoint and the features your app needs.

Popular picks (reasoning & chat):

The numeric rates in this table are checked against the live `/api/pricing`
card in CI. Other price references are outside that check; use the dated
[pricing page](https://aiwave.live/pricing) before estimating a purchase.

| Model | Best for | Rate |
|---|---|---|
| `deepseek-v4-flash` | Fast, cheap reasoning | $0.30 / $1.20 per 1M |
| `deepseek-v4-pro` | Flagship reasoning | $1.32 / $3.96 per 1M |
| `glm-5` | Balanced general use | $1.55 / $4.96 per 1M |
| `kimi-k3` | Long-context workloads | see [pricing](https://aiwave.live/pricing) |
| `qwen3.8-max` | Qwen flagship | see [pricing](https://aiwave.live/pricing) |

## 5. AI video (experimental)

> **Status: experimental.** The video endpoint occasionally surfaces upstream
> channel errors while we harden it. Try it, but don't build production
> workflows on it yet. Keep task IDs and reconcile usage before resubmitting
> an uncertain paid operation.

The same key can access eligible AI video routes — Kling, Seedance, Hailuo,
Wan, and Vidu. Check the exact model and account-group eligibility before use.

```bash
bash examples/video_curl.sh "A red sports car drifting through a neon city"
```

Full list of video models: [aiwave.live/models](https://aiwave.live/models).

## 6. Prompt library sample

**[aiwave-video-pack](https://github.com/AIWaveAPI/aiwave-video-pack)** has
four bilingual video-prompt starting points. The author-reported single runs
do not have public clips or task receipts, so the visual effects are not
independently validated. Check model eligibility and the
[CC BY-NC terms](https://creativecommons.org/licenses/by-nc/4.0/) before use.

## 7. Handle the common responses

Ready-to-copy handlers for every code below live in
[`examples/error_handling.py`](examples/error_handling.py) and
[`examples/error_handling.mjs`](examples/error_handling.mjs), with the full
decision table in [docs/TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md).

- `401`: check that the key is present and the `Bearer` prefix is included.
- `402`: add balance or use an enabled account group with available quota.
- `404`: model ID not found or retired — the handler suggests the closest ID from the live catalog.
- `429`: for the chat example, use `Retry-After` with bounded backoff. For a
  potentially billable video submission, inspect task history and usage before
  any new POST.
- `5xx`: keep the request id, retry only when the operation is safe to repeat.
- Video tasks with an uncertain terminal state: keep the task ID and check status or usage before resubmitting — see the troubleshooting doc.

## 8. Estimate your cost

Before you build, know what the workload will cost. `scripts/cost.py` reads the
same live endpoint as the pricing page — no API key needed.

```bash
# One model, your own numbers
python3 scripts/cost.py --model deepseek-v4-flash --messages 500 \
  --avg-input 2000 --avg-output 500

# Compare several models on a preset workload (chat / agent)
python3 scripts/cost.py --compare glm-5,kimi-k3,deepseek-v4-pro --preset agent

# Video routes are billed per clip
python3 scripts/cost.py --preset video --model kling-v2-6 --group "Visual Team" --clips 30
```

Every run prints the fetch time, pricing version and selected account group.
The estimator refuses to quote a model that is not listed for that group or
whose group multiplier is not published. The video preset uses 10 clips per day
unless `--clips` is supplied. Per-call figures use the published base rate;
request-specific duration, mode or other multipliers may change the final
charge. Reconcile an actual request in Console before budgeting. A catalog
entry is not proof that the route is healthy for your key.

## 8b. Continuous verification

Main-branch pushes and pull requests run [CI](.github/workflows/ci.yml): Python
3.8/3.10/3.12 and Node 18/20 syntax checks and offline tests. A scheduled
live-catalog check also runs daily across six selected developer-facing
repositories. Counts and model IDs are verified against the site's published
full catalog ([llms.txt](https://aiwave.live/llms.txt), all account groups);
the anonymous `/api/pricing` card is a default-group subset of it. The live
check covers tracked route/family/video counts, matching backticked model IDs,
and the three numeric Popular picks rates in this README. It does not audit
every price, account-group route, or repository in the organization.

Model catalogs drift. For a tracked count mismatch, the checker prints the
`file:line` and the current count. Use the sync command to propose count
updates, then review the diff. Model-ID findings require separate review:

```bash
python3 scripts/sync_claims.py --repo-root <path-to-selected-repos>   # proposes tracked count updates
python3 scripts/verify_claims.py --repo-root <path-to-selected-repos>  # verifies tracked counts only
git diff                                                        # review before committing
```

The last verified snapshot, with its UTC timestamp and catalog source, is
recorded in [`catalog-claims.json`](catalog-claims.json).

## 9. Contributing & support

Found a wrong price? That's the most useful contribution you can make — see
[CONTRIBUTING.md](CONTRIBUTING.md). For other questions, use
[Discussions](https://github.com/AIWaveAPI/aiwave-quickstart/discussions) or
open a structured [issue](https://github.com/AIWaveAPI/aiwave-quickstart/issues/new/choose).

Security issues: **do not open a public issue** — see [SECURITY.md](SECURITY.md).

## 10. Use AIWave in Claude Code

The setup script currently configures Claude Code only. It previews the field names
that will change without printing your key or existing configuration values,
retains a private backup of the original file, and refuses to overwrite edits
made after setup.

```bash
read -r -s -p "AIWave API key: " AIWAVE_API_KEY; printf '\n'; export AIWAVE_API_KEY
python3 scripts/aiwave-setup.py --dry-run        # preview, writes nothing
python3 scripts/aiwave-setup.py                  # configure Claude Code
python3 scripts/aiwave-setup.py --restore        # restore if unchanged since setup
```

The script writes the Messages API base `https://aiwave.live` (no path
prefix — Claude Code appends `/v1/messages`) to `~/.claude/settings.json`.
Its default model ID is `claude-sonnet-5-coding-team`; check current access
and price in
the [live catalog](https://aiwave.live/api/pricing) before use. Run
`python3 scripts/test_aiwave_setup.py` and
`python3 -m unittest scripts.test_aiwave_setup_safety` for offline checks.

**Codex CLI setup is paused.** Current Codex rejects the script's former
`wire_api = "chat"` configuration. AIWave's Responses API compatibility
with Codex has not yet passed an end-to-end test, so the script refuses
`--tool codex` and `--tool both` before writing either file. Merely changing
the value to `responses` would not establish streaming, tool-call, or
continuation support. If you previously used this script for Codex,
`--restore --tool codex` can restore a verified, unchanged installation
made by the newer backup format. Older `*.aiwave.bak` files require manual
review; the script will not overwrite later edits automatically.

## 11. Connect WorkBuddy with your own AIWave key

The [WorkBuddy guide](docs/WORKBUDDY.md) covers a local, reversible Windows
setup. Start with `python scripts/workbuddy_connect.py plan` to see the exact
model IDs and current catalog-based price estimates before any file changes.
The installer prompts for **your** AIWave key locally and never prints it.
WorkBuddy's connection test and actual tasks can incur usage charges; verify
the model and bill in your AIWave Console. Catalog eligibility is not a claim
that every WorkBuddy capability has been tested.

## Repository layout

- `examples/curl.sh` — minimal shell request
- `examples/python.py` — OpenAI Python client
- `examples/node.mjs` — OpenAI Node client
- `examples/video_curl.sh` — AI video generation + polling (curl)
- `examples/video_python.py` — video generation (submit → poll → URL)
- `examples/video_node.mjs` — same flow in Node.js
- `.env.example` — local variable names only
- `scripts/cost.py` — estimate cost from live prices
- `scripts/workbuddy_connect.py` — preview, add, verify, and undo local WorkBuddy models
- `examples/error_handling.py` / `error_handling.mjs` — copy-paste error handlers
- `docs/TROUBLESHOOTING.md` — full error decision table

This repository contains examples, not credentials. Replace the model ID with
one that fits your workload and verify current pricing before production use.
