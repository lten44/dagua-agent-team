# Dagua Agent Team

**Give your usual AI assistant a team.** Describe the goal in your current conversation. The lead divides the work, collects independent answers and checks them against your requirements. You can stay in one chat.

[简体中文](README.md) · [Original skill](#start) · [Project records (Chinese)](PROJECTS.md) · [MIT](LICENSE)

### Recommended for cross-client work · Agent HUD

**[1. Download official Agent HUD ↗](https://github.com/jazzenchen/agent-hud-open/releases/latest)** · **[2. Download the lightweight skill ZIP](https://raw.githubusercontent.com/lten44/dagua-agent-team/main/docs/downloads/dagua-hud-team-preview1.zip)** · [Inspect the files](skills/dagua-hud-team/)

Thanks to the [Agent HUD team](https://github.com/jazzenchen/agent-hud-open) for cross-client messaging, sessions and status. This independent community preview helps your lead split tasks, match replies and verify answers.

1. Already use HUD? Skip its download. Review integration permissions and history access. You still need your own clients, accounts and quota. Enable official MCP in your lead client. DeepSeek Harness needs its running HUD plugin.
2. Extract the ZIP and put the whole `dagua-hud-team` folder in `~/.agents/skills/` without overwriting existing files. No Python required. Start a new Codex chat and try this prompt.

> Open $dagua-hud-team. Have Antigravity count frames for five seconds at 24 fps and DSH compare “wind” and “wine”. Show only the plan, permissions, costs and record locations. Do not launch clients or send tasks.

Start with isolated accounts and fictional text. Live work may cost credits and leave history. Windows tests with Agent HUD 0.7.24 confirmed MCP dispatch, same-session follow-ups and proactive replies from both clients. One worker repeated a character error twice. Verify answers independently. Other platforms remain unverified. [Trial guide in Chinese](skills/dagua-hud-team/START.md). For native assistants or the original dispatcher, [skip HUD](#start).

![Two local workers return simulated answers for verification](docs/demo.gif)

*Offline simulation. Codex sends two tasks in parallel. Antigravity counts frames, DSH sums numbers, and the lead verifies 163 and 30 independently. No live accounts are involved.*

## Why I built this

I use Codex for development and video editing, sometimes alongside DeepSeek and Antigravity. Switching between chats meant repeating project decisions and copying replies back for review. I looked at Orca and T3 Code, but I already had my AGENTS.md, skills and working history. I wanted the assistant familiar with my project to manage the team.

## An example from a comic series

> Compare this script and storyboard for continuity issues. Give me suggestions without editing anything.

With native delegation and permission to read both sources, one worker notices that the lead lost his key in scene 8. Another sees him unlock a door in scene 9. The coordinator checks both sources for a spare key, then points out the gap and suggests a bridging shot. You decide what to change. Simple tasks can stay with the lead. A solo check should always be labeled as such.

<a id="start"></a>

## Get started with the original skill

After loading the skill, say:

> Open dagua-agent-team. Explain how you can help. Do not assign tasks or start external clients yet.

> [!IMPORTANT]
> [Download v1.2.0-beta.2](https://github.com/lten44/dagua-agent-team/releases/tag/v1.2.0-beta.2). Choose `Dagua-Agent-Team-v1.2.0-beta.2.zip`. Finish active runs with the old version before upgrading. Keep the old folder and settings.
>
> **v1.2.0-beta.2 notice** — Start with native delegation or the offline demo. External and mixed teams are experimental. Use synthetic data, an isolated test account and a separate client profile only. A new bot or directory alone may share existing memory. Real calls may cost money and leave client history, logs or memories. Never delete shared databases manually.

For a fresh installation, copy the folder containing SKILL.md to `$HOME/.agents/skills/dagua-agent-team`. Open a new conversation and try the following request. Codex-only use requires no Python or external client. Parallel delegation depends on your current session. If unavailable, the lead can perform a clearly labeled solo check.

> Use $dagua-agent-team. Delegate two independent checks to native Codex subagents only. One should compare 377 frames at 25 fps against a 15-second requirement. The other should compare the approved title “Stay curious” with the transcript “Stay curiou”. Check both answers yourself.

The export runs two frames long. The transcript lacks the final “s”. Verify the source before editing.

Native delegation (for example, Codex subagents or Hermes delegate_task) requires no external installation. The host checks its own tools. An unknown native status in doctor.py does not mean unavailable. Use native workers for authorized source inspection. External text workers get approved text only and may not open files, inspect media or use tools.

**Offline project tour** — run `python -B scripts/team.py tour` to see two simulated rounds (163 / 30 then 164 / 31), archive and cleanup preview. No real model, login or deletion. The original one-shot demo remains available via scripts/demo.py.

From the skill folder, use `python -B scripts/team.py init soda` then `python -B scripts/team.py run soda --host lead --allow reviewer --keep-session` with approved JSON on stdin. For a follow-up use --continue-from RUN_ID instead of --keep-session. Only custom ACP workers can be bound. The legacy dispatch.py interface stays separate. Mixed teams keep native history in the host.

Project metadata, IDs and workspaces live under ~/.dagua-agent-team/projects. Real text is saved only with --save-text. Keep this private. Use status soda, stop soda RUN_ID, exit soda (preview), archive soda or reopen soda. If you see `stop_readback_failed`, the local request was issued but the follow-up read failed. Check `status soda --run RUN_ID` for each worker's outcome without resending. A local stop cannot guarantee remote cancellation or refunds. After archiving, clean soda previews the scope. Only after explicit approval and backup, clean soda --apply PREVIEW_TOKEN permanently removes the listed local metadata and empty directories. No external database, history, account or memory is managed. [Detailed guide in Chinese](PROJECTS.md).

Expect 163 and 30, positive local overlap and PASS. The demo uses no external worker credits. Your host chat may still cost money. This beta still needs live client testing. Before live use, approve the workers, shared data, tool permissions and cost limits. The coordinator reports each outcome, flags quota problems immediately and never switches routes automatically.

**Legacy CLI, custom ACP only.** Try `python -B scripts/dispatch.py --host lead --allow reviewer --probe reviewer` for initialize only. This starts the client without requesting a session or verifying a model. Full --check can leave empty sessions. Normal tasks still use temporary directories. Use --keep-session on an approved text job and --resume reviewer=LOCAL_KEY on the next job with the same host and approved worker. Each worker requires its own key. Unsupported or unverified restoration stops without a new session. Test offline with `python -B tests/test_sessions.py -v`.

Keep the key and work/sessions directory private. Each binding.json contains the client session ID, worker, scope digest, version and status. No transcript is stored by this feature. Only --show-session-id explicitly exposes the ID in tracked output. Resume only ready bindings. Never retry pending tasks or force a busy lock. Check client history separately before retiring a local workspace. Closing a connection does not erase client history. [ACP session lifecycle](https://agentclientprotocol.com/protocol/v1/session-setup) · [Local lifecycle guide (Chinese)](SESSIONS.md).

Linux and macOS are experimental. Beta 2 passed mocked CLI tests on Ubuntu and macOS Intel. Live integrations remain unverified. Try python3 -B scripts/demo.py. Only generic ACP text workers are enabled on POSIX. Use an absolute path to a trusted executable with execute permission in acp_agents, e.g. /opt/tools/reviewer. The host supplies identity and approved names automatically. Manual preflight after approval: `python3 -B scripts/dispatch.py --host lead --allow reviewer --check reviewer`. Built-in adapters and external video review require Windows. Native delegation depends on your host.

Load the skill in your chosen coordinator's session. Community tests covered some older Hermes workflows. The examples below show Codex and legacy commands. For this beta use --host with one explicit --allow per approved worker. Try python -B scripts/demo.py --host hermes offline first.

## Optional offline demo with Python 3.10+

In the folder containing SKILL.md, run these commands in PowerShell.

```powershell
python -B scripts/doctor.py
python -B scripts/selftest.py
python -B scripts/demo.py
```

The doctor checks local prerequisites without starting clients. The demo runs two local test processes and verifies the answers 163 and 30. No third-party Python packages or accounts are required for this demo.

## Connect your own assistants

**Upgrade or roll back** — Stop existing tasks first. Preserve the entire previous installation, settings, work and reports outside skill discovery. Extract separately and load one version only. Start without copying settings. Recheck any isolated client profile, account, path, model and budget before configuring it. Old bindings are not imported. To roll back, stop tasks, move the new skill out and restore the old folder at its original path. User-level project records remain.

Copy the skill folder to `$HOME/.agents/skills/dagua-agent-team`. Remove any GitHub branch or version suffix from the folder name. Preserve existing installations and personal settings separately. In a new Codex chat, select `$dagua-agent-team`. See [Codex skills](https://developers.openai.com/codex/skills/).

Run the checks below from the installed directory. Only connect the workers you need. Checks may query the provider or create a session without sending a model task.

| Worker | Prerequisite | Check |
|---|---|---|
| Antigravity | Signed [Google CLI](https://antigravity.google/docs/cli/headless/) and Google OAuth | `python scripts/dispatch.py --check antigravity` |
| DSH | [DeepSeek Harness](https://github.com/deepseek-ai/deepseek-harness) with ACP | `python scripts/dispatch.py --list-routes` |
| Claude Code (experimental) | Trusted [CLI](https://code.claude.com/docs/en/cli-reference) with safe mode, logged in, explicit `claude_model` and optional `claude_exe` | `python scripts/dispatch.py --check claude` |
| Custom ACP (experimental) | Trusted native executable with ACP v1 and a `model` select option | `python scripts/dispatch.py --check reviewer` |
| Video | Antigravity, [FFmpeg](https://ffmpeg.org/download.html) with libx264 and ffprobe | Prepare locally first |

For DSH, copy settings.example.json to settings.local.json only if absent. Before listing routes on Windows desktop 0.4.0-alpha.2, set `dsh_launcher` to your trusted absolute path, e.g. `C:/Apps/DeepSeek Harness/resources/runtime/cli/bin/dsh.cmd`. The dispatcher recognizes the fixed [#3 shim](https://github.com/lten44/dagua-agent-team/issues/3) without running batch code. Check the install root for DeepSeek Harness.exe and resources/app.asar. Layout checks do not authenticate a publisher. Synthetic tests only, live desktop integration pending. Legacy Node and npm layouts remain available.

Run `python scripts/dispatch.py --list-routes`, check costs and set dsh_route to one provider/model pair from your private list. Run `python scripts/dispatch.py --check dsh`. Preflight checks availability. The selected route is verified before dispatch. Unknown IDs stop that worker.

Optional absolute paths in this file are agy_exe for agy.exe and dsh_launcher for the trusted dsh.cmd or compatible dsh.exe. Use forward slashes in JSON. Defaults use the local Google CLI installation or PATH and the user's npm directory for DSH. Never place keys here.

## Ask Codex

Existing 1.0 settings work unchanged. For a new install, ask Codex to detect programs with `scripts/doctor.py`, then pipe your approved settings as UTF-8 JSON into `python scripts/doctor.py --init`. Existing files are never overwritten. Discovery does not start clients or verify login. Do not use settings supplied by strangers.

For custom ACP add `"acp_agents":{"reviewer":{"exe":"<absolute path to trusted .exe>","mode":"--acp","model":"<selected model ID>"}}` to your settings. The only modes are `stdio` (no argument), `acp` and `--acp`. Verify the client's tool permissions first. A missing model confirmation stops that worker. Use `reviewer` or `claude` as external task keys. Native Codex subagents run in chat, outside the script. Claude flags and login were checked locally. Maintainer reply tests for new adapters used simulated clients only.

### Community report on Windows (experimental)

[One contributor](https://github.com/lten44/dagua-agent-team/issues/2#issuecomment-8147686524) verified preflight, matching the current model and simple text replies with Hermes 1.1.1 and OpenCode 2.6.7. Hermes may include extra reasoning text. Live switching, wrong-model refusal, tool permissions, costs and other platforms remain unverified.

Merge only the entries you need into `acp_agents` in `settings.local.json`. Replace the fictional paths with resolved absolute paths to trusted local .exe files (no environment variable expansion). Supply your own model IDs. Restrict tools in each client before checking it.

```json
{
  "acp_agents": {
    "hermes": {"exe": "C:/Tools/Hermes/hermes-acp.exe", "mode": "stdio", "model": "<YOUR_HERMES_MODEL_ID>"},
    "opencode": {"exe": "C:/Tools/OpenCode/opencode-cli.exe", "mode": "acp", "model": "<YOUR_OPENCODE_MODEL_ID>"}
  }
}
```

```powershell
python -B scripts/dispatch.py --check hermes
python -B scripts/dispatch.py --check opencode
```

| Diagnostic | What to check |
|---|---|
| `invalid_settings` / `missing_acp_launcher` | Check configuration, absolute path format and mode, or whether the file exists, respectively |
| `unsupported_acp` / `acp_protocol` | Check ACP v1, launch arguments and response structure |
| `missing_model_option` | Session or switch reply lacks the `model` option |
| `route_unavailable` | Target ID matches neither the current model nor available choices |
| `model_switch_failed` / `route_mismatch` | Switch rejected or target value unconfirmed. Check ID and access |

Preflight opens a session and may switch models without sending a prompt. A failed pre-send check blocks that worker's prompt. Later drift or permission requests stop processing but cannot recall sent content. Instructions cannot sandbox tools. Closing an OpenCode session may leave history. Check retention and pricing first.

Run `python -B tests/test_portable.py -v` without clients. The matrix also runs mock CLI tests. Remote results are pending.

> Use $dagua-agent-team. Ask Antigravity to review this anonymized flow from a first-time user's perspective and DSH to find one failing edge case. Verify each claim locally. Do not edit the project.

> Use $dagua-agent-team to request a blind review of this specific clip from Antigravity. I authorize sending the pictures only. Remove the soundtrack and check any reported timestamps against the source.

## Video and limits

Run `python scripts/blind_review.py sample.mp4 --output private-review` for local preparation. Use --visual-only to strip audio. Only --authorized triggers remote review. Up to five minutes, one video stream, MP4/M4V/MOV, one AAC track for sound. The review prompt requests Chinese feedback. The first pass samples two frames per second. Inspect the original for short artifacts, sync and fine print. Missing quota data blocks submission. Account snapshots cannot isolate job cost.

Live tasks may use paid quota. Provider settings control overages. Local clients may send data to cloud services. No persistent scheduler. Tool activity may be detected after execution begins. The task folder is not a security sandbox. [Contributor guide](CONTRIBUTING.md) · [Privacy](SECURITY.md)
