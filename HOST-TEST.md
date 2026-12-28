# 大瓜团队 · Windows 主控自选预览 1

## 快速开始 · 加载技能后复制这句话

> 请用 dagua-agent-team 带我入门。告诉我何时需要协作、谁当主控、怎样选助手。只允许你在技能目录运行一次离线演示，收回两份模拟答案并独立验算。不要登录、改配置或调用真实助手。不能执行就说明原因。

看到模拟结果 163 和 30、重叠时间大于零及 PASS 即通过。演示不消耗外部助手额度，主控对话本身可能计费。Hermes 主控待实测。首次真实派工前先批准助手、资料、工具权限和费用范围。主控报告各路成败，遇到额度问题立即提醒，不自动换线。

先在 Windows 电脑离线验包，再让你选定的 Bot 试运行同一条命令。主控是实际加载技能、执行命令和验收的会话。参数只声明身份，不会替你登录或创建 Bot。

## 1　先验包

用 Python 3.10+。解压到新目录，在含 SKILL.md 的文件夹打开 PowerShell。不要覆盖旧版，不需要设置账号或安装 SDK。

```powershell
python -B scripts/demo.py --host hermes
python -B scripts/demo.py --host studio-lead
python -B tests/test_host.py -v
python -B tests/test_portable.py -v
```

两次演示均应有两个 sent、两个 received、本地重叠时间大于零和 PASS。两个独立模拟进程固定回复，主控脚本分别验算 6×25+13＝163 和 11+19＝30。没有访问真实助手。两套测试应分别通过 2 项和 5 项。

## 2　选一个主控

- Hermes 新 Bot 请先核对该 Agent 的 HERMES_HOME，将 dagua-agent-team 文件夹放在它的 skills 目录中。默认位置为 ~/.hermes/skills/dagua-agent-team/SKILL.md。新开该 Bot 的私有会话，确认可通过技能列表或 skill_view 读取本版。检查技能与终端工具是否获准，以及终端能否访问同一台 Windows 机器和该目录。容器、远程或 WSL 终端不能假定满足条件。不要放开全局权限。不同 Agent 仍可能共享本机 CLI 登录。
- Codex 可放在用户 ~/.agents/skills 下，新会话用 $dagua-agent-team。只用原生子代理时照旧，无需外部调度。
- 其他宿主按其技能机制加载或明确让它读取本目录 SKILL.md。没有执行或回收能力时只能指导手动测试。CLI 仍限 Windows。

在选定的 Bot 会话发送页首的快速开始提示词即可。

演示本身不调模型，向真实 Bot 发消息仍可能花费该 Bot 额度。请自行决定是否批准。验收时区分手动命令成功、Bot 实际调用成功和真实多助手回传。

## 3　可选真实测试，单独授权

先按 README 配置自己的线路、客户端权限及费用上限。不得将主控或其别名再当助手。以下只适用于 Hermes 主控且你明确批准反重力和 DSH 的情形。先分别预检，均通过且确认费用后才运行第二段。

```powershell
python -B scripts/dispatch.py --host hermes --allow antigravity --check antigravity
python -B scripts/dispatch.py --host hermes --allow dsh --check dsh
```

```powershell
'{"antigravity":"Return only 6*25+13.","dsh":"Return only 11+19."}' | python -B -X utf8 scripts/dispatch.py --host hermes --allow antigravity --allow dsh
```

ID 用小写字母开头，可含数字、下划线和短横线。每个同主控别名另加 --host-alias 别名。每个授权助手单独给 --allow，须与任务键集合相等。旧命令保留兼容，不含这些参数时没有名单保护。身份和批准由宿主与用户确认，脚本无法识别未声明的别名、同账号或伪造参数。子进程继承递归标记，不能替代权限隔离。禁止工具、回派和敏感资料。客户端可能保留历史。遇到额度、权限异常立即告知并停止该路，不自动重试。未提供 Codex CLI worker。

反馈请给系统、Python 与宿主版本、技能能否发现、终端运行位置类型、哪一步成功或失败、脱敏错误码及是否收到两份结果。不发账号、配置、完整日志、聊天或路径。

参考 [Hermes 技能](https://hermesagent.com/docs/user-guide/features/skills)、[Agent 环境](https://hermesagent.com/docs/user-guide/profiles)、[工具集](https://hermesagent.com/docs/reference/toolsets-reference)、[Codex 技能](https://developers.openai.com/codex/skills/)。
