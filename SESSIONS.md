# ACP 会话 · 旧版命令兼容指南

本文仅适用于直接执行 dispatch.py。使用项目模式的记录路径、查询和续聊请看 [项目指南](PROJECTS.md)，两种模式不混用。

只适用于已配置的自选 `acp_agents` 文本助手。内置反重力、DSH、Claude 和原生子代理沿用原流程。普通派工仍是独立临时目录，不记录会话。以下用 lead 表示当前主控，reviewer 表示另一个已授权的助手。请替换为自己的名称，POSIX 下可用 python3。

## 想确认能连上，不想制造空会话

> 只探测 reviewer 的 ACP 握手，不建会话、不发题，不验证模型。

```sh
python -B scripts/dispatch.py --host lead --allow reviewer --probe reviewer
```

| 入口 | 实际行为 | 结果含义 |
|---|---|---|
| doctor.py | 只检查本地配置和文件 | 不启动客户端 |
| --probe reviewer | 启动客户端，只发 initialize | handshake_ok，route_verified 为 false。resume_method 为 null 表示未声明恢复能力 |
| --check reviewer | 建会话、核验或尝试切换指定模型，支持时关闭 | preflight_ok，无 prompt，客户端可能留下空会话 |
| 正式任务 | 每次重新核验模型，再发题 | 无需反复预检，不因探测成功而免除校验 |

探测不能保证客户端启动时无副作用、没有联网或收费。真实任务按用户批准的费用、权限、材料范围执行。

## 需要接着聊时才开启

> 让 reviewer 做第一轮，保留本地续聊索引。下次我说继续时，用同一会话，恢复不了就停。

以下两条命令会发送真实任务，请分别确认授权。只想离线测试，运行 `python -B tests/test_sessions.py -v` 即可。

```sh
echo '{"reviewer":"Remember the number 39 for this conversation."}' | python -B scripts/dispatch.py --host lead --allow reviewer --keep-session
echo '{"reviewer":"Add 4 to that number."}' | python -B scripts/dispatch.py --host lead --allow reviewer --resume reviewer=REPLACE_WITH_LOCAL_KEY
```

首轮收到 session_bound 时间点只表示已取得绑定，等收到 received 再继续。把第二行占位符换成第一轮 session_key 的 32 位小写十六进制值。该值是本机随机索引，不是客户端 ID。多路时每路一个 --allow 和 --resume 名称=索引，全部任务键须对应，不能把未匹配的任务变成新会话。每路独立，某路失败时其他已授权任务可能已运行，不要整批重试。

只在明确保留时创建 `work/sessions/<key>/workspace`。同层的 `binding.json` 只含版本、助手名、客户端 session_id、绑定摘要和状态，不保存题目、答复、凭据或配置原文。仅在本人私有终端需要核对 ID 时可加 `--show-session-id` 并避免录屏。默认输出和普通派工不显示原始 ID。回执本身包含答案，请勿公开。请使用私人可写目录，不要把整个安装目录同步给他人。

## 失败、重启和清理

- 每次检查主控、助手、程序及参数、模型、部分配置目录和固定工作目录。不允许自由指定 cwd，不接收原始会话 ID。切换账号、项目或敏感资料范围时请开新会话，脚本无法识别同一配置下所有账号变化。摘要只防误绑，无法防本地恶意篡改。请在客户端限制工具权限，固定目录不是沙箱。
- 优先按握手使用 session/resume，仅声明 loadSession 时用 session/load。回放文字不计入本轮回答。恢复时必须确认当前模型，收到错误或未确认模型、权限请求、工具调用或错误会话 ID 即停止。不会自动切换模型、重试另一种方法或调用 session/new。无法证明客户端内部保留了完整历史，需要实际验算。
- resume_unsupported、resume_failed 表示无法恢复。session_binding_mismatch、session_storage_invalid 或 session_path_invalid 时检查原有配置、路径与权限，勿修改记录绕过检查。绑定只在 ready 状态允许接续。unverified 表示建立后尚未核验，pending 表示发送阶段可能已发生费用。遇到 session_not_ready 先在客户端核对，不要重发。
- 同一索引只允许一个进程持有 active 目录锁。session_busy 时先等待。异常退出后可能保留锁，请核对进程和客户端历史。只有本人确定已无任何运行进程、状态为 ready 且确认要恢复，才手动移除该索引下的空 active 目录。不要强行解锁或改状态。
- 成功后在声明支持时调用 session/close 释放连接。它不保证删除历史。需要归档时由本人在可信客户端用本地记录中的 ID 核对，再决定如何处理。停用本地索引前先检查 workspace 是否有需保留的文件，确认无任务后自行备份或移除该索引目录。两处生命周期独立。此技能不读取客户端会话列表，不调用删除或归档接口，不接管长期记忆。

依据 [ACP 初始化](https://agentclientprotocol.com/protocol/v1/initialization)、[会话生命周期](https://agentclientprotocol.com/protocol/v1/session-setup)、[模型配置](https://agentclientprotocol.com/protocol/v1/session-config-options)、[Hermes ACP](https://hermesagent.com/docs/user-guide/features/acp)、[OpenCode ACP](https://opencode.ai/docs/cli/acp/)。[社区反馈 #4](https://github.com/lten44/dagua-agent-team/issues/4) 提供了版本线索。当前 [Hermes](https://github.com/NousResearch/hermes-agent/blob/main/acp_adapter/gateway_server.py) 和 [OpenCode](https://github.com/anomalyco/opencode/blob/dev/packages/cli/src/acp/service.ts) 源码有恢复能力声明，具体客户端仍以实际握手为准。仅在模拟客户端完成本功能测试。
