# Dagua Agent Team

[简体中文](README.md) · **1.0.0-beta.1** · Windows · Python 3.10+ · [MIT](LICENSE)

Ask Codex to send separate tasks to Antigravity and DeepSeek Harness (DSH), collect their answers and check the evidence. Either worker can run on its own. For video, Antigravity gets a separate blind review with neutral filenames.

![Two local workers return simulated answers for verification](docs/demo.gif)

## Try it offline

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
| Video | Antigravity, [FFmpeg](https://ffmpeg.org/download.html) with libx264 and ffprobe | Prepare locally first |

For DSH, copy settings.example.json to settings.local.json and replace dsh_route with one complete pair of provider and model IDs from your local list. Check the cost first. Run `python scripts/dispatch.py --check dsh`. The selected route is verified before dispatch. Unknown IDs stop that worker. Keep your route list private.

Optional absolute paths in this file are agy_exe for agy.exe and dsh_launcher for the trusted dsh.cmd or compatible dsh.exe. Use forward slashes in JSON. Defaults use the local Google CLI installation or PATH and the user's npm directory for DSH. Never place keys here.

## Ask Codex

> Use $dagua-agent-team. Ask Antigravity to review this anonymized flow from a first-time user's perspective and DSH to find one failing edge case. Verify each claim locally. Do not edit the project.

> Use $dagua-agent-team to request a blind review of this specific clip from Antigravity. I authorize sending the pictures only. Remove the soundtrack and check any reported timestamps against the source.

## Video and limits

Run `python scripts/blind_review.py sample.mp4 --output private-review` for local preparation. Use --visual-only to strip audio. Only --authorized triggers remote review. Up to five minutes, one video stream, MP4/M4V/MOV, one AAC track for sound. The review prompt requests Chinese feedback. The first pass samples two frames per second. Inspect the original for short artifacts, sync and fine print. Missing quota data blocks submission. Account snapshots cannot isolate job cost.

Live tasks may use paid quota. Provider settings control overages. Local clients may send data to cloud services. No persistent scheduler. Tool activity may be detected after execution begins. The task folder is not a security sandbox. [Contributor guide](CONTRIBUTING.md) · [Privacy](SECURITY.md)
