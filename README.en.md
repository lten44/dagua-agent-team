# Dagua Agent Team

> [!IMPORTANT]
> **Early beta notice (2026-12-29):** External-agent session tracking, continuation and cleanup are still being improved. For now, start with native delegation in your current agent or the offline demo. We do not recommend connecting external clients that hold important conversations, memories or work data. Real external calls may consume quota and leave client-owned history; do not manually delete shared client databases. A newer version is undergoing independent testing. Previous versions and history remain available.

[简体中文](README.md) · **1.1.0-beta.1** · [Windows download](https://github.com/lten44/dagua-agent-team/releases/tag/v1.1.0-beta.1) · [MIT](LICENSE)

**Keep your Codex workflow and add teammates when you need them.**

After looking at Orca and T3, I wanted to keep working in the conversation where my project decisions already lived. This skill lets Codex apply your AGENTS.md, familiar skills and acceptance criteria when it divides a task and checks the results. External workers only need the specific material you approve.

Copy the folder containing SKILL.md to `$HOME/.agents/skills/dagua-agent-team`. Open a new conversation and try the following request. Codex-only use requires no Python or external client. Parallel delegation depends on your current session. If unavailable, the lead can perform a clearly labeled solo check.

> Use $dagua-agent-team. Delegate two independent checks to native Codex subagents only. One should compare 377 frames at 25 fps against a 15-second requirement. The other should compare the approved title “Stay curious” with the transcript “Stay curiou”. Check both answers yourself.

The export runs two frames long. The transcript lacks the final “s”. Verify the source before editing.

![Two local workers return simulated answers for verification](docs/demo.gif)

## Optional offline demo on Windows with Python 3.10+

In the folder containing SKILL.md, run these commands in PowerShell.

```powershell
python -B scripts/doctor.py
python -B scripts/selftest.py
python -B scripts/demo.py
```

The doctor checks local prerequisites without starting clients. The demo runs two local test processes and verifies the answers 163 and 30. No third-party Python packages or accounts are required for this demo.

## Connect your own assistants

Copy the skill folder to `$HOME/.agents/skills/dagua-agent-team`. Remove any GitHub branch or version suffix from the folder name. Preserve existing installations and personal settings separately. In a new Codex chat, select `$dagua-agent-team`. See [Codex skills](https://developers.openai.com/codex/skills/).

Run the checks below from the installed directory. Only connect the workers you need. Checks may query the provider or create a session without sending a model task.

| Worker | Prerequisite | Check |
|---|---|---|
| Antigravity | Signed [Google CLI](https://antigravity.google/docs/cli/headless/) and Google OAuth | `python scripts/dispatch.py --check antigravity` |
| DSH | [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) with ACP | `python scripts/dispatch.py --list-routes` |
| Claude Code (experimental) | Trusted [CLI](https://code.claude.com/docs/en/cli-reference) with safe mode, logged in, explicit `claude_model` and optional `claude_exe` | `python scripts/dispatch.py --check claude` |
| Custom ACP (experimental) | Trusted native executable with ACP v1 and a `model` select option | `python scripts/dispatch.py --check reviewer` |
| Video | Antigravity, [FFmpeg](https://ffmpeg.org/download.html) with libx264 and ffprobe | Prepare locally first |

For DSH, copy settings.example.json to settings.local.json and replace dsh_route with one complete pair of provider and model IDs from your local list. Check the cost first. Run `python scripts/dispatch.py --check dsh`. The selected route is verified before dispatch. Unknown IDs stop that worker. Keep your route list private.

Optional absolute paths in this file are agy_exe for agy.exe and dsh_launcher for the trusted dsh.cmd or compatible dsh.exe. Use forward slashes in JSON. Defaults use the local Google CLI installation or PATH and the user's npm directory for DSH. Never place keys here.

## Ask Codex

Existing 1.0 settings work unchanged. For a new install, ask Codex to detect programs with `scripts/doctor.py`, then pipe your approved settings as UTF-8 JSON into `python scripts/doctor.py --init`. Existing files are never overwritten. Discovery does not start clients or verify login. Do not use settings supplied by strangers.

For custom ACP add `"acp_agents":{"reviewer":{"exe":"<absolute path to trusted .exe>","mode":"--acp","model":"<selected model ID>"}}` to your settings. The only modes are `stdio` (no argument), `acp` and `--acp`. Verify the client's tool permissions first. A missing model confirmation stops that worker. Use `reviewer` or `claude` as external task keys. Native Codex subagents run in chat, outside the script. Claude flags and login were checked locally. Replies for the new adapters were tested with simulated clients only.

> Use $dagua-agent-team. Ask Antigravity to review this anonymized flow from a first-time user's perspective and DSH to find one failing edge case. Verify each claim locally. Do not edit the project.

> Use $dagua-agent-team to request a blind review of this specific clip from Antigravity. I authorize sending the pictures only. Remove the soundtrack and check any reported timestamps against the source.

## Video and limits

Run `python scripts/blind_review.py sample.mp4 --output private-review` for local preparation. Use --visual-only to strip audio. Only --authorized triggers remote review. Up to five minutes, one video stream, MP4/M4V/MOV, one AAC track for sound. The review prompt requests Chinese feedback. The first pass samples two frames per second. Inspect the original for short artifacts, sync and fine print. Missing quota data blocks submission. Account snapshots cannot isolate job cost.

Live tasks may use paid quota. Provider settings control overages. Local clients may send data to cloud services. No persistent scheduler. Tool activity may be detected after execution begins. The task folder is not a security sandbox. [Contributor guide](CONTRIBUTING.md) · [Privacy](SECURITY.md)
