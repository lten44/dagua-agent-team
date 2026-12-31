# Dagua Agent Team

Give Codex a goal and let it divide the work, collect replies and check the results.

| How much do you want to see? | Start here |
| --- | --- |
| One line in Codex saying who got the task and what came back | [In-chat summary](#simple) · original skill |
| Watch progress while Codex assigns tasks, follows up and checks answers | [Collaboration dashboard](#board) · Agent HUD + lightweight skill |

<a id="simple"></a>

## In-chat summary

[Download the original Beta 2](https://github.com/lten44/dagua-agent-team/releases/download/v1.2.0-beta.2/Dagua-Agent-Team-v1.2.0-beta.2.zip), extract the `dagua-agent-team` folder into `~/.agents/skills/` and start a new Codex chat.

> Open $dagua-agent-team. Ask one native assistant to compare “wind” and “wine”. In one sentence, tell me who you asked, the question, their reply and your verdict. If delegation is unavailable, say so.

This uses your host's native delegation. No background pop-ups or guaranteed links to client history. For DSH, the original skill requires Windows, Python, a configured DeepSeek Harness and isolated test accounts and profiles. Use fictional data.

<a id="board"></a>
<a id="start"></a>

## Collaboration dashboard

**Already using Agent HUD? What does the lightweight skill add?**

[Agent HUD](https://github.com/jazzenchen/agent-hud-open) alone lets you see who's busy, exchange messages and check available quota readings. Add the [lightweight skill](skills/dagua-hud-team/SKILL.md) if you want Codex to manage the task from start to finish. It's a set of instructions for Codex. You don't need the original dispatcher.

- **Before sending**, Codex splits the work, explains who will receive what and whose quota it will use, and waits for authorization.
- **To collect results**, Codex reads each session directly and matches the answer to its question. Ask a follow-up and it uses the original session or tells you why it can't.
- **Before reporting**, Codex recalculates figures or compares the original text and shows the evidence for any corrections.

<a href="https://github.com/jazzenchen/agent-hud-open">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-dark.webp">
    <img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-light.webp" alt="The bots take turns at work" width="100%">
  </picture>
</a>

In one test, Antigravity counted frames while DeepSeek checked subtitles. The script said “橘子汽水” and the subtitle said “橘子水”. DeepSeek twice said “气” was missing. Codex compared the characters and found the missing third character was “汽”. That's why I kept the verification step.

<a href="https://github.com/jazzenchen/agent-hud-open"><img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-hud-loop.webp" alt="Official Agent HUD hover panel and sessions demo" width="760"></a>

*HUD handles cross-client messaging, so I've paused development of my own dispatcher. The original remains available. Both animations come from [Agent HUD](https://github.com/jazzenchen/agent-hud-open). Give the original project a star if you like those little bots!*

1. [Get official Agent HUD](https://github.com/jazzenchen/agent-hud-open/releases/latest) and connect your own clients.
2. [Download the lightweight skill · Preview 2](https://raw.githubusercontent.com/lten44/dagua-agent-team/main/docs/downloads/dagua-hud-team-preview2.zip), extract the `dagua-hud-team` folder into `~/.agents/skills/` and start a new Codex chat.

When upgrading, back up the previous version outside the skills folder first. Try a natural request, or name `$dagua-hud-team` explicitly.

> Have Antigravity count frames for eight seconds at 25 fps and DSH count cards in seven boxes of six. Collect and verify the answers. Show me the plan and wait for my approval before sending.

**Four answers, no manual approvals in our test.** On Windows with HUD 0.7.24, Codex read two text answers and two same-session follow-ups with auto-approval off. Explicit push replies, other tools or permission checks may still require approval.

Keep the DSH plugin online. Hover over a message bubble for the reply. Returning to the original session depends on the client. [Inline previews and quick replies are a feature request](https://github.com/jazzenchen/agent-hud-open/issues/394). Live tasks can use credits and leave history. Start with fictional material.

[Skill files](skills/dagua-hud-team/) · [Original guide and demo](https://github.com/lten44/dagua-agent-team/blob/fc7b361aaca45047a80ab8799a349487ecdca9f5/README.en.md) · [简体中文](README.md)
