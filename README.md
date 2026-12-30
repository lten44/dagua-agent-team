# 大瓜 Agent Team

在 Codex 里把活分出去。回信来了，你想看多少？

| 想怎么用 | 从这里开始 |
| --- | --- |
| 只想知道发了什么、对方怎么回 | [极简消息提醒](#simple) · 在当前对话看一句话 |
| 想看谁在忙、谁回了消息、还剩多少额度 | [完整协作看板](#board) · Agent HUD + 轻量 Skill |

<a id="simple"></a>
<a id="只用-dsh-也可以"></a>

## 极简消息提醒

> 示例 · 我请 DSH 核对「微风」和「微凤」，它说第 2 个字不同，我核过了，是「风」和「凤」。

只要这一句？用[原版大瓜团队 Skill](SKILL.md)，让 Codex 在当前对话里简报就行。

[下载原版 Beta 2](https://github.com/lten44/dagua-agent-team/releases/download/v1.2.0-beta.2/Dagua-Agent-Team-v1.2.0-beta.2.zip) · [原版说明](https://github.com/lten44/dagua-agent-team/blob/fc7b361aaca45047a80ab8799a349487ecdca9f5/README.md) · [配置 DSH](https://github.com/lten44/dagua-agent-team/blob/fc7b361aaca45047a80ab8799a349487ecdca9f5/README.md#只用-dsh-也可以)

解压后把 `dagua-agent-team` 文件夹放到 `~/.agents/skills/`，新开 Codex 对话试试。

> 打开 $dagua-agent-team。请一个原生助手核对「微风」和「微凤」差在哪。最后只用一句话告诉我发给了谁、问了什么、对方怎么回、你核对的结果。没有可用助手就直说。

这句先用宿主自带的助手。要指定 DSH，原版需在 Windows 配好 Python 和 DeepSeek Harness，并用隔离账号、独立配置和虚构内容测试。极简提醒只在对话里汇报，没有后台弹窗，也不保证能跳回客户端历史。

<a id="board"></a>
<a id="start"></a>
<a id="install"></a>

## 完整协作看板

<a href="https://github.com/jazzenchen/agent-hud-open">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-dark.webp">
    <img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-light.webp" alt="小机器人接力工作" width="100%">
  </picture>
</a>

我剪视频时，让 Codex 找反重力算帧数、找 DeepSeek 查字幕。[Agent HUD](https://github.com/jazzenchen/agent-hud-open) 能显示会话和读到的额度。看回信就悬停在消息气泡上，卡片里的「回到会话」要看客户端是否支持。

<a href="https://github.com/jazzenchen/agent-hud-open"><img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-hud-loop.zh-CN.webp" alt="Agent HUD 官方演示，悬停展开面板、查看会话" width="760"></a>

1. **[下载官方 Agent HUD](https://github.com/jazzenchen/agent-hud-open/releases/latest)**，接好你自己的 AI 客户端。已经装好就跳过。
2. **[下载大瓜轻量 Skill 测试版](https://raw.githubusercontent.com/lten44/dagua-agent-team/main/docs/downloads/dagua-hud-team-preview1.zip)**，解压后把 `dagua-hud-team` 文件夹放到 `~/.agents/skills/`，新开 Codex 对话说一句：

> 打开 $dagua-hud-team。让反重力算帧数，让 DeepSeek 查字幕。先告诉我怎么分工、会发出去什么、花谁的额度，等我确认再开始。

Windows + HUD 0.7.24 实测两边都能主动回信、原会话追问。真实调用可能扣额度、留历史，先用虚构内容试试。

DSH 需要启用 HUD 插件并保持在线。怕错过气泡，可在「设置 → HUD」把当前屏幕的「消息消失间隔」改为「不消失」。[消息预览与快捷回复已向作者提议](https://github.com/jazzenchen/agent-hud-open/issues/394)。

[轻量版试用卡](skills/dagua-hud-team/START.md) · [轻量版源码](skills/dagua-hud-team/) · [English](README.en.md)

---

自研调度器暂停开发，原版继续保留。新路线用 HUD 传消息，大瓜 Skill 负责分工、追问和验收。有次 DeepSeek 连着两轮把「汽水」的「汽」认成「气」，所以验收这步我还是留着。😂

两张动图来自 [Agent HUD 官方仓库](https://github.com/jazzenchen/agent-hud-open)，喜欢这排小机器人，欢迎给原作者点颗 ⭐。
