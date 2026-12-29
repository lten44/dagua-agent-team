# 1.2.0-beta.2

- Windows 项目记录读写遇到短暂占用时有限重试。持续拒绝访问或记录损坏仍会报错。
- 停止与收尾按运行号协调。已发出但回读失败会明确提示，逐路结果以 status 为准。升级前请用旧版本完成或停止在跑的任务。
- 通过模拟流式助手覆盖并发 status、重复 stop、回读失败与最终记录核对。外部模式仍为实验。

Windows project storage now retries transient access conflicts within a fixed limit. Stop requests are coordinated with finalization. A failed readback after signaling is reported separately. Verify each worker via status. Finish active runs with the original version before upgrading. External integrations remain experimental.

# 1.2.0-beta.1

- 优先当前宿主原生委派，提供离线两轮体验。可选项目索引支持查记录、本地停止、归档、恢复与清理预览。旧的一次性入口保留。
- 外部和混合仍为隔离账号实验。仅自选 ACP 可尝试显式绑定续聊。Windows 内置线路保留独立校验。Linux / macOS 仅试用通用 ACP 文本与离线模拟。
- 默认只记项目元数据，真实全文逐轮选择。退出不删除。客户端历史、费用及记忆由相应服务管理，未完成真实端到端验收。升级前请读 [使用说明](README.md)。

Native-first onboarding and a two-round offline tour. Optional project records, local stop, archive, reopen and cleanup preview coexist with legacy commands. External and mixed modes require isolated test accounts. Only custom ACP workers can attempt continuation. Built-in adapters require Windows. Project metadata is the default. Real transcripts are opt-in per round. Exit keeps records. Live client history, memory and billing remain unverified. See [upgrade guidance](README.en.md).

# 1.1.0-beta.1

沿用 Codex 项目约定和既有技能。可只用原生子代理，或组合外部助手。新增离线发现、首次配置保护、实验性 Claude Code 和 ACP 文本接入。保留旧版路由、额度告警和反重力审片流程。

Use native Codex delegation in supported sessions. Adds offline discovery, create-only local setup, and experimental Claude Code and ACP text workers. Existing settings and video review still work.

# 1.0.0-beta.1

相对群内分享版，增加离线双进程演示、环境诊断、英文说明、自动测试和白名单打包。优先使用 DSH 桌面版启动器指定的运行环境。拒绝重复助手键。视频审片前无法读取额度时会停止外发。

Adds offline two-process demos, diagnostics, an English guide, tests and allowlisted packaging. Prefers the desktop DSH launcher's runtime, rejects duplicate job keys and blocks video submission if quota is unknown.
