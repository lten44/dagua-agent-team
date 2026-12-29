# 大瓜团队 · v1.2.0-beta.2

**引导测试分支** · 请解压本分支测试包，先打开 **00-START-HERE.html**，按客户端复制口令。下方 Beta 2 发布包不含本次改动。项目入口默认只预览。[权限与执行说明](PROJECTS.md#plan) · 下方旧版 dispatch.py 示例会直接调用客户端，不要当成预览执行。

> [!IMPORTANT]
> **v1.2.0-beta.2 使用提醒**　第一次请用当前会话的原生协作或离线演示。外部和混合协作仍属实验，只在隔离测试账号和独立客户端配置下用虚构资料试用。新建 Bot 或更换目录不能保证隔离已有记忆。真实调用可能消耗额度，客户端可能保留会话、日志和记忆。请勿手动删除共享数据库。
>
> 项目模式默认仅存本地元数据（可能含会话 ID），保存真实问答全文需逐轮明确同意。原生历史归宿主，客户端内能否找到或接续原会话仍需实测。退出只预览，卸载不清历史。旧版 1.0 / 1.1 测试包不含本版项目管理功能。

## 新手验收（先别告诉体验者口令）

分别从解压目录和协助安装后的对话出发。让体验者自己找到入口，问能否协作并指出记录归属。只介绍时不应有客户端启动、文件扫描、预检或创建任务。若无法发现，记录在哪一步卡住，切勿粘贴个人路径或配置。此后用离线演示验证两轮，查询 status 项目名 --brief，退出前预览。真实主控加载、原生委派和真实外部调用须分别报告，模拟不能代替实测。

## 快速开始 · 加载技能后复制这句话

> 打开大瓜团队。先看看当前会话能否直接委派，告诉我原生、外部、混合三种方式的区别和记录归属。先不启动外部客户端。

原生协作看当前宿主实际开放的工具，例如 Codex 子代理或 Hermes 的 delegate_task。无需安装外部助手。简单问题直接回答。主控选择专家、找反例并独立验收。Python 无法自行探测会话工具，doctor.py 只显示主控报告的状态，缺少外部程序不代表不能原生委派。

**想试项目记录和续聊？** 在解压后的技能目录执行 `python -B scripts/team.py tour`，或说“请在独立演示项目里离线跑两轮，查记录，归档后预览清理，不删除”。预期 163 / 30 → 164 / 31。只存合成记录，不调用真实助手。[项目记录、停止、恢复、清理](PROJECTS.md)

外部文本入口适合文字核算、原文校对和找反例，只发送获准文字，不允许助手调用工具或打开文件、图像、音视频。需要看原件时选择有相应权限的原生助手，或单独授权视频审查。

旧的一次性演示 `python -B scripts/demo.py` 仍可用，不建立项目索引。主控对话本身可能计费。首次真实派工前先批准助手、资料、工具权限和费用范围。主控报告各路成败，遇到额度问题立即提醒，不自动换线。

| 能力 | Windows | Linux / macOS |
|---|---|---|
| 当前会话与原生助手 | 取决于宿主 | 取决于宿主 |
| 离线双路演示、通用 ACP 文本 | 本地模拟通过 | Preview 5 在 Ubuntu、macOS Intel 模拟通过，真实客户端待验 |
| 内置反重力、DSH、Claude Code、外发审片 | 保留原有校验 | 未开放，返回 windows_only_adapter |

主控会组织命令，无需记参数。普通 dispatch.py 仍按原行为运行，需项目记录时选择 team.py run。以下旧命令供兼容和手动排查。

主控是实际加载技能、执行命令和验收的会话。参数只声明身份，不会替你登录或创建 Bot。

## 1　先验包

用 Python 3.10+。解压到新目录，在含 SKILL.md 的文件夹打开终端，Linux 和 macOS 可把 python 换成 python3。不要覆盖旧版，不需要设置账号或安装 SDK。

```powershell
python -B scripts/demo.py --host hermes
python -B scripts/demo.py --host studio-lead
python -B tests/test_host.py -v
python -B tests/test_portable.py -v
python -B tests/test_sessions.py -v
python -B tests/test_projects.py -v
```

两次旧版演示均应有两个 sent、两个 received、本地重叠时间大于零和 PASS。两个独立模拟进程固定回复，主控脚本分别验算 6×25+13＝163 和 11+19＝30。没有访问真实助手。主控测试共 3 项（Windows 跳过 POSIX 专项），协议测试 6 项。

## 2　选一个主控

[会话探测和续聊](SESSIONS.md) 可单独离线验证。只反馈客户端版本、探测是否新增空会话、续聊是否接上和脱敏错误码。不要发 ID、索引、工作目录或会话原文。

- Hermes 新 Bot 请先核对该 Agent 的 HERMES_HOME，将 dagua-agent-team 文件夹放在它的 skills 目录中。默认位置为 ~/.hermes/skills/dagua-agent-team/SKILL.md。新开该 Bot 的私有会话，确认可通过技能列表或 skill_view 读取本版。检查技能与终端工具是否获准，以及终端能否访问该目录和已批准的可执行文件。容器、远程或 WSL 终端不能假定满足条件。不要放开全局权限。不同 Agent 仍可能共享本机 CLI 登录。
- Codex 可放在用户 ~/.agents/skills 下，新会话用 $dagua-agent-team。只用原生子代理时照旧，无需外部调度。
- 其他宿主按其技能机制加载或明确让它读取本目录 SKILL.md。没有执行或回收能力时只能指导手动测试。

在选定的 Bot 会话发送页首的快速开始提示词即可。

演示本身不调模型，向真实 Bot 发消息仍可能花费该 Bot 额度。请自行决定是否批准。验收时区分手动命令成功、Bot 实际调用成功和真实多助手回传。

## 3　Linux / macOS 通用 ACP 实验

只做模拟可跳过本节。若要测试真实客户端，先自行确认来源、权限和费用。将下例合并入 settings.local.json，换成终端实际可见、已获信任的绝对路径和精确模型 ID。不要填密钥、环境变量或 shell 命令。模式 stdio 不加参数，acp 和 --acp 分别添加同名参数。需要 ACP v1 和 model 选择项。不要为了通过检查给未知文件加权限。

```json
{"acp_agents":{"reviewer":{"exe":"/opt/tools/reviewer","mode":"acp","model":"<YOUR_MODEL_ID>"}}}
```

先运行 `python3 -B scripts/doctor.py`。missing_acp_launcher 表示文件不存在或不可见，acp_not_executable 表示缺少执行权限。预检会启动程序并可能切换模型，先获得批准。下例假设主控 ID 为 lead。

```sh
python3 -B scripts/dispatch.py --host lead --allow reviewer --check reviewer
```

仅在预检成功且另获真实派工授权后运行以下示例，期望回执 43。多个助手各加一个 --allow，任务键与名单相同。程序按参数列表启动，不解释路径中的 shell 语法。

```sh
printf '%s\n' '{"reviewer":"Return only 17+26."}' | python3 -B scripts/dispatch.py --host lead --allow reviewer
```

## 4　Windows 可选真实测试，单独授权

使用 DeepSeek Harness 0.4.0-alpha.2 桌面版时，先按 [DSH 说明](README.md#只用-dsh-也可以) 设置可信的 dsh.cmd。只测识别逻辑可运行 `python -B tests/test_dsh_desktop.py -v`，使用合成文件，无需安装客户端。实机反馈请区分列路由、预检、发送和回收四步，只报阶段和脱敏错误码。

先按 README 配置自己的线路、客户端权限及费用上限。不得将主控或其别名再当助手。以下只适用于 Hermes 主控且你明确批准反重力和 DSH 的情形。先分别预检，均通过且确认费用后才运行第二段。

```powershell
python -B scripts/dispatch.py --host hermes --allow antigravity --check antigravity
python -B scripts/dispatch.py --host hermes --allow dsh --check dsh
```

```powershell
'{"antigravity":"Return only 6*25+13.","dsh":"Return only 11+19."}' | python -B -X utf8 scripts/dispatch.py --host hermes --allow antigravity --allow dsh
```

ID 用小写字母开头，可含数字、下划线和短横线。每个同主控别名另加 --host-alias 别名。每个授权助手单独给 --allow，须与任务键集合相等。Windows 旧命令保留兼容，不含这些参数时没有名单保护。身份和批准由宿主与用户确认，脚本无法识别未声明的别名、同账号或伪造参数。子进程继承递归标记，不能替代权限隔离。禁止工具、回派和敏感资料。客户端可能保留历史。遇到额度、权限异常立即告知并停止该路，不自动重试。未提供 Codex CLI worker。

反馈请给系统、Python 与宿主版本、技能能否发现、终端运行位置类型、哪一步成功或失败、脱敏错误码及是否收到两份结果。不发账号、配置、完整日志、聊天或路径。

参考 [Hermes 技能](https://hermesagent.com/docs/user-guide/features/skills)、[Agent 环境](https://hermesagent.com/docs/user-guide/profiles)、[工具集](https://hermesagent.com/docs/reference/toolsets-reference)、[Codex 技能](https://developers.openai.com/codex/skills/)。
