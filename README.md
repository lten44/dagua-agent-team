# 大瓜 Agent Team

<a href="https://github.com/jazzenchen/agent-hud-open">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-dark.webp">
    <img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-bots-row-light.webp" alt="小机器人接力工作" width="100%">
  </picture>
</a>

**本来想自己做一套多 AI 调度，后来用上了 [Agent HUD](https://github.com/jazzenchen/agent-hud-open)。好用，还好玩，我决定不重复造轮子了。**

我平时在 Codex 里写代码、剪视频，想让反重力和 DeepSeek 分头帮忙，又懒得在几个窗口之间搬消息。实测下来，HUD 能把任务发出去，两个助手都能主动回信，还能在原对话接着问。

所以，**自研调度器先停在这里，老版本留着。** 大瓜团队精简成一个小 Skill，负责分工、追问和验收。为啥还要验收？有次 DeepSeek 连着两轮把「汽水」的「汽」认成「气」。😂

<a href="https://github.com/jazzenchen/agent-hud-open"><img src="https://raw.githubusercontent.com/jazzenchen/agent-hud-open/v0.7.24/docs/videos/agent-hud-loop.zh-CN.webp" alt="Agent HUD 官方演示，悬停展开面板、查看会话" width="760"></a>

*两张动图都来自 [Agent HUD 官方仓库](https://github.com/jazzenchen/agent-hud-open)。尤其喜欢这排小机器人，干活还有戏。喜欢的话，去给原作者点颗 ⭐ 吧！*

<a id="start"></a>
<a id="install"></a>

## 我也想试试

1. **[下载官方 Agent HUD](https://github.com/jazzenchen/agent-hud-open/releases/latest)**，接好你自己的 AI 客户端。已经装好就跳过。
2. **[下载大瓜轻量 Skill 测试版](https://raw.githubusercontent.com/lten44/dagua-agent-team/main/docs/downloads/dagua-hud-team-preview1.zip)**，解压后把 `dagua-hud-team` 文件夹放到 `~/.agents/skills/`，新开 Codex 对话说一句：

> 打开 $dagua-hud-team。让反重力算帧数，让 DeepSeek 查字幕。先告诉我怎么分工、会发出去什么、花谁的额度，等我确认再开始。

Windows + HUD 0.7.24 实测过上述通信流程。真实调用可能扣额度、留历史，先用虚构内容试试。

<a id="只用-dsh-也可以"></a>

[轻量版试用卡](skills/dagua-hud-team/START.md) · [查看源码](skills/dagua-hud-team/) · [原版说明和旧演示](https://github.com/lten44/dagua-agent-team/blob/fc7b361aaca45047a80ab8799a349487ecdca9f5/README.md) · [English](README.en.md)
