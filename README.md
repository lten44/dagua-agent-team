# 大瓜 Agent Team

在 Codex 里说一次目标，让它分工、收回结果，再帮你核一遍。

| 想怎么用 | 从这里开始 |
| --- | --- |
| 只想知道发了什么、对方怎么回 | [极简消息提醒](#simple) · 在当前对话看一句话 |
| 想看协作进度，也想让 Codex 分工、追问、验收 | [完整协作看板](#board) · Agent HUD + 轻量 Skill |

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

**装了 Agent HUD，还要装大瓜轻量 Skill 吗？**

只想看谁在忙、收发消息、查额度，用 [Agent HUD](https://github.com/jazzenchen/agent-hud-open) 就够了。想把整件事交给 Codex 跟到底，再加[轻量 Skill](skills/dagua-hud-team/SKILL.md)。它是一套写给 Codex 的协作步骤，不用装原版调度器。

- **发出去前**，Codex 拆好任务，说明谁会收到哪些内容、用谁的额度，等你授权。
- **收结果时**，Codex 直接读各自会话里的答案，核对是哪一题。你要追问，它会接着原会话问，连不上就告诉你。
- **交结果前**，Codex 自己重算、对原文，把发现的错误和依据一起告诉你。

<a href="https://github.com/jazzenchen/agent-hud-open">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-dark.webp">
    <img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-light.webp" alt="小机器人接力工作" width="100%">
  </picture>
</a>

比如我让反重力算帧数、DeepSeek 查字幕。原稿是「橘子汽水」，字幕写成「橘子水」。DeepSeek 连着两次说缺的是「气」，Codex 逐字核对，发现缺的是第 3 个字「汽」。这就是我保留验收这一步的原因。😂

<a href="https://github.com/jazzenchen/agent-hud-open"><img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-hud-loop.zh-CN.webp" alt="Agent HUD 官方演示，悬停展开面板、查看会话" width="760"></a>

1. **[下载官方 Agent HUD](https://github.com/jazzenchen/agent-hud-open/releases/latest)**，接好你自己的 AI 客户端。已经装好就跳过。
2. **[下载大瓜轻量 Skill · Preview 2](https://raw.githubusercontent.com/lten44/dagua-agent-team/main/docs/downloads/dagua-hud-team-preview2.zip)**，解压后把 `dagua-hud-team` 文件夹放到 `~/.agents/skills/`，升级时先把旧版备份到技能目录外。新开 Codex 对话，直接说一句就能试。

> 让反重力算 25 帧每秒的 8 秒短片有几帧，让 DSH 算 7 盒每盒 6 张的卡片有几张。你把结果收回来核一遍。先看计划，等我确认再发题。

**实测 4 份答案，0 次手动审批。** Windows + HUD 0.7.24 实测，两位助手各答一题、各追问一轮，Codex 当轮收齐，自动审批保持关闭。只测了纯文字任务。明确要求主动推送、使用其他工具或遇到权限限制时，仍可能需要批准。真实调用可能扣额度、留历史。

自然语言没匹配时，点名 `$dagua-hud-team`。DSH 需要启用 HUD 插件并保持在线。收到推送时，悬停在消息气泡上看回信，「回到会话」要看客户端是否支持。怕错过气泡，可在「设置 → HUD」把「消息消失间隔」改为「不消失」。[消息预览与快捷回复已向作者提议](https://github.com/jazzenchen/agent-hud-open/issues/394)。

[轻量版试用卡](skills/dagua-hud-team/START.md) · [轻量版源码](skills/dagua-hud-team/) · [English](README.en.md)

---

HUD 已经把跨客户端通信做好了，所以我暂停开发自研调度器，原版继续保留。两张动图来自 [Agent HUD 官方仓库](https://github.com/jazzenchen/agent-hud-open)，喜欢这排小机器人，欢迎给原作者点颗 ⭐。
