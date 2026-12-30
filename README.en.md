# Dagua Agent Team

| How much do you want to see? | Start here |
| --- | --- |
| One line in Codex saying who got the task and what came back | [In-chat summary](#simple) · original skill |
| Live sessions, reply bubbles and available quota readings | [Collaboration dashboard](#board) · Agent HUD + lightweight skill |

<a id="simple"></a>

## In-chat summary

[Download the original Beta 2](https://github.com/lten44/dagua-agent-team/releases/download/v1.2.0-beta.2/Dagua-Agent-Team-v1.2.0-beta.2.zip), extract the `dagua-agent-team` folder into `~/.agents/skills/` and start a new Codex chat.

> Open $dagua-agent-team. Ask one native assistant to compare “wind” and “wine”. In one sentence, tell me who you asked, the question, their reply and your verdict. If delegation is unavailable, say so.

This uses your host's native delegation. No background pop-ups or guaranteed links to client history. For DSH, the original skill requires Windows, Python, a configured DeepSeek Harness and isolated test accounts and profiles. Use fictional data.

<a id="board"></a>
<a id="start"></a>

## Collaboration dashboard

<a href="https://github.com/jazzenchen/agent-hud-open">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-dark.webp">
    <img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-light.webp" alt="The bots take turns at work" width="100%">
  </picture>
</a>

**I tried [Agent HUD](https://github.com/jazzenchen/agent-hud-open) and decided to pause work on my own dispatcher.** I wanted to stay in Codex while Antigravity and DeepSeek took separate tasks. With HUD, both replied directly and handled follow-ups in the same sessions.

The original dispatcher stays available. The lightweight skill helps the lead divide work, follow up and check answers. One worker repeated a typo twice, so that last step matters.

<a href="https://github.com/jazzenchen/agent-hud-open"><img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-hud-loop.webp" alt="Official Agent HUD hover panel and sessions demo" width="760"></a>

*Both animations come from [Agent HUD](https://github.com/jazzenchen/agent-hud-open). I love those little bots. Give the original project a star if you do too!*

1. [Get official Agent HUD](https://github.com/jazzenchen/agent-hud-open/releases/latest) and connect your own clients.
2. [Download the lightweight preview](https://raw.githubusercontent.com/lten44/dagua-agent-team/main/docs/downloads/dagua-hud-team-preview1.zip), extract the `dagua-hud-team` folder into `~/.agents/skills/` and start a new Codex chat.

> Open $dagua-hud-team. Have Antigravity count frames and DeepSeek check subtitles. Show me the plan, data sharing and costs first. Wait for my approval.

Both clients sent replies and handled follow-ups on Windows with HUD 0.7.24. Keep the DSH plugin online. Hover over a message bubble for the reply. Returning to the original session depends on the client. [Inline previews and quick replies are a feature request](https://github.com/jazzenchen/agent-hud-open/issues/394). Live tasks can use credits and leave history. Start with fictional material.

[Skill files](skills/dagua-hud-team/) · [Original guide and demo](https://github.com/lten44/dagua-agent-team/blob/fc7b361aaca45047a80ab8799a349487ecdca9f5/README.en.md) · [简体中文](README.md)
