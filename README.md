# Dagua Agent Team

> [!IMPORTANT]
> [下载 v1.2.0-beta.2](https://github.com/lten44/dagua-agent-team/releases/tag/v1.2.0-beta.2)（发布后可用）。请选附件 `Dagua-Agent-Team-v1.2.0-beta.2.zip`。升级前请用原版结束在跑的任务，保留旧目录和配置。
>
> **v1.2.0-beta.2 使用提醒**　第一次请用当前会话的原生协作或离线演示。外部和混合协作仍属实验，只在隔离测试账号和独立客户端配置下用虚构资料试用。新建 Bot 或更换目录不能保证隔离已有记忆。真实调用可能消耗额度，客户端可能保留会话、日志和记忆。请勿手动删除共享数据库。
>
> 项目模式默认仅存本地元数据（可能含会话 ID），保存真实问答全文需逐轮明确同意。原生历史归宿主，客户端内能否找到或接续原会话仍需实测。退出只预览，卸载不清历史。旧版 1.0 / 1.1 测试包不含本版项目管理功能。

请求停止后请用 `status 项目名 --run 运行号` 核对每个助手的最终状态。看到 `stop_readback_failed` 时，本地请求已发出，回读失败。请只查状态，不自动重发。详见[停止说明](PROJECTS.md)。

## 快速开始 · 加载技能后复制这句话

> 打开大瓜团队。先看看当前会话能否直接委派，告诉我原生、外部、混合三种方式的区别和记录归属。先不启动外部客户端。

原生协作看当前宿主实际开放的工具，例如 Codex 子代理或 Hermes 的 delegate_task。无需安装外部助手。简单问题直接回答。主控选择专家、找反例并独立验收。Python 无法自行探测会话工具，doctor.py 只显示主控报告的状态，缺少外部程序不代表不能原生委派。

**想试项目记录和续聊？** 在解压后的技能目录执行 `python -B scripts/team.py tour`，或说“请在独立演示项目里离线跑两轮，查记录，归档后预览清理，不删除”。预期 163 / 30 → 164 / 31。只存合成记录，不调用真实助手。[项目记录、停止、恢复、清理](PROJECTS.md)

外部文本入口适合文字核算、原文校对和找反例，只发送获准文字，不允许助手调用工具或打开文件、图像、音视频。需要看原件时选择有相应权限的原生助手，或单独授权视频审查。

旧的一次性演示 `python -B scripts/demo.py` 仍可用，不建立项目索引。主控对话本身可能计费。首次真实派工前先批准助手、资料、工具权限和费用范围。主控报告各路成败，遇到额度问题立即提醒，不自动换线。

[English](README.en.md) · **v1.2.0-beta.2** · [先读测试说明](HOST-TEST.md) · [MIT](LICENSE)

**只查能不能连上？** 对已配置的自选 ACP 助手说“只探测握手，不建会话”。需要保留上下文时再说“保留这次会话，下次接着聊”。[续聊、权限和清理说明](SESSIONS.md)。普通任务仍相互隔离。

| 能力 | Windows | Linux / macOS |
|---|---|---|
| 当前会话与原生助手 | 取决于宿主 | 取决于宿主 |
| 离线双路演示、通用 ACP 文本 | 本地模拟通过 | Preview 5 在 Ubuntu、macOS Intel 模拟通过，真实客户端待验 |
| 内置反重力、DSH、Claude Code、外发审片 | 保留原有校验 | 未开放，返回 windows_only_adapter |

主控会组织命令，无需记参数。普通 dispatch.py 仍按原行为运行，需项目记录时选择 team.py run。以下旧命令供兼容和手动排查。

在自己选定的主助手会话加载技能。下文以 Codex 和旧版兼容命令为例。新测试请按上方说明显式指定主控和获准助手。[社区反馈](https://github.com/lten44/dagua-agent-team/issues/5) 覆盖旧版 Hermes 主控的部分本地流程，新版真实客户端待复测。

**在你已经用惯的对话里，给自己加几个助手。**

我也看过 Orca 和 T3。对我来说，最费时间的是换一个工作台之后，还得把平时怎么拆任务、怎么验收、哪些地方不能动，再磨合一遍。我的项目约定写在 AGENTS.md 里，常用方法做成了 Skills，很多决定就在当前对话里。所以我把多助手协作也做成了一个 Codex Skill。

还是在原来的对话里说需求。Codex 负责拆任务，把每个助手需要的材料分别交给它们，收回结果，再按你的标准复核。项目不用搬家。外部助手不会自动拿到你的历史对话或个人记忆。

| 手头有什么 | 从哪里开始 |
|---|---|
| 只有 Codex | [安装技能](#install)后用下方示例，无需 Python 或第三方账号。独立并行需要当前会话支持子代理 |
| 反重力、DSH 或其中之一 | 按第三节接入。视频盲审仅支持反重力 |
| Claude Code 或其他 ACP 客户端 | 第三节有实验性文本接入。先用无敏感内容的小任务验证 |

### 复制到有原生委派能力的宿主试试

> 使用 dagua-agent-team，只用当前会话的原生委派工具（如 Hermes delegate_task），请并行委派两个子代理。A 核对时长，要求 15 秒、25 fps，实际 377 帧。B 核对片尾文字，确认稿是“让灵感被看见”，字幕抄录是“让灵感被看”。你收回结果再验算，说明哪些还得看原片。不要调用外部助手。

预期能查出多了 2 帧（0.08 秒），抄录末尾少了“见”。没看原片，无法判断该删哪两帧，也需要回看字幕确认漏字发生在哪一步。当前环境没有子代理时，主控会说明限制并可自行分项检查。

![离线演示：Codex 派工，两条模拟线路回传 163 和 30，分别验算](docs/demo.gif)

上图是另外一个双路离线模拟，不需要账号或额度。本项目由社区独立开发，真实调用可能使用云端服务和账号额度。

## 1　可选的离线自检

解压整个 ZIP。在含有 SKILL.md 的文件夹里打开 PowerShell，运行

```powershell
python -B -X utf8 .\scripts\doctor.py
python -B -X utf8 .\scripts\selftest.py
python -B -X utf8 .\scripts\demo.py
```

第一条只查环境，缺少不用的客户端可以忽略。第二条检查安全退出与回执。第三条启动两个本地模拟进程。如果看到 `PASS | verified 163 and 30`，说明离线派发与验算成功。真实登录另查。

脚本需要 [Python 3.10 或更新版本](https://www.python.org/downloads/)。下文为 Windows 示例，Linux 和 macOS 请看 [POSIX 测试步骤](HOST-TEST.md)。脚本只用 Python 标准库。没有附带客户端、账号、视频、密钥或第三方程序。

<a id="install"></a>

## 2　安装到自己的 Codex

把包含 SKILL.md 的文件夹复制到用户目录下的 `.agents\skills\`。使用 GitHub 源码包时去掉文件夹名的分支或版本后缀，统一命名为 **dagua-agent-team**。主要文件如下

```text
%USERPROFILE%\.agents\skills\dagua-agent-team\
    SKILL.md
    README.md
    settings.example.json
    agents\openai.yaml
    scripts\team.py
    scripts\dispatch.py
    scripts\blind_review.py
    scripts\selftest.py
    scripts\doctor.py
    scripts\demo.py
```

不要把 ZIP 或多套一层的同名文件夹放进去。已有同名版本时保留原目录和个人配置，先比较再更新。在 Codex 新对话中输入 `$dagua-agent-team` 选择技能。未出现时重启 Codex 并核对上述位置。[Codex 技能目录说明](https://developers.openai.com/codex/skills/)

**升级与回退**　先停妥旧任务，保留旧目录、配置、work 和报告在技能扫描目录之外。解压新包到独立目录，只加载一个版本。先用原生或离线演示，无需复制旧配置。外部实验请重新核对隔离账号、路径、模型和费用，按需配置。旧绑定不自动迁移。回退时停妥任务，移出新目录后恢复原目录和原路径。用户目录下的项目记录会保留。

## 3　按需接入外部助手

在安装好的 dagua-agent-team 文件夹中打开 PowerShell。可让 Codex 代查环境，先发这段话

> 使用 $dagua-agent-team 帮我配置团队。先做离线检测，不启动其他客户端。告诉我哪些能接入，哪些还没验证。等我选定助手、程序和模型再生成配置。不要发模型请求，不显示凭据。

首次配置可以让 Codex 把你选好的字段组成 UTF-8 JSON，通过标准输入传给 `python -B -X utf8 scripts/doctor.py --init`。它只新建 settings.local.json，已存在就停止。也可以手动复制 settings.example.json 后填写。配置文件只能来自你信任的本机环境。不要把模型密钥写进去。

### 只接 Claude Code（实验性）

需要支持安全模式和工具开关的 [Claude Code CLI](https://code.claude.com/docs/en/cli-reference)。用自己的客户端登录，把 `claude_model` 设为你已确认可用和计费方式的模型 ID。自动检测原生和部分 npm 安装，必要时用 `claude_exe` 指定可信的 claude.exe 绝对路径。

运行 `python -B scripts/dispatch.py --check claude` 检查参数和登录。真实派工键为 `claude`，脚本向 CLI 指定模型，禁用内置工具、MCP 扩展和会话保存。无法据此确认后端实际结算的模型。预检不验证模型权限。只发脱敏文本。

### 接一个自选 ACP 助手（实验性）

适用于采用标准输入输出、协议版本 1、支持 [configOptions](https://agentclientprotocol.com/protocol/session-config-options) 且模型项 ID 为 `model` 的程序。只允许指定本机可信可执行文件的绝对路径（Windows 限 .exe），启动模式限 `stdio`（无附加参数）、`acp` 或 `--acp`。客户端需自行完成登录。把下面的字段合入个人配置，两个占位值必须替换。

```json
{
  "acp_agents": {
    "reviewer": {"exe": "<可信程序的绝对路径>", "mode": "--acp", "model": "<已选模型ID>"}
  }
}
```

运行 `python -B scripts/dispatch.py --check reviewer`。预检会启动程序、建立会话并核对模型，不发题。实际任务中用 `reviewer` 作键。可配置多个不同名称，使用小写字母开头，后续可含数字、短横线或下划线。客户端不能确认指定模型时停止该路。仅发现 Gemini、OpenCode 或 Ollama 命令不代表支持派工。

**验证范围**　Claude Code 已做本机参数和登录检查。维护者对新接入口的回传和三路并发仅做过模拟测试。

### Windows 社区实测示例（实验性）

[一位贡献者的实测记录](https://github.com/lten44/dagua-agent-team/issues/2#issuecomment-8147686524)覆盖 Hermes 1.1.1 和 OpenCode 2.6.7 的预检、当前模型匹配和简单文本回传。Hermes 可能附带额外推理文字。未验证真实换模、拒绝错误模型、工具权限、计费或其他系统。

将需要的条目合入 `settings.local.json` 的 `acp_agents`，保留原条目。示例路径是虚构的，请换成本机可信、已解析的绝对 .exe 路径（不会展开环境变量）和各客户端自己的模型 ID。先在客户端限制工具权限，再逐路预检。

```json
{
  "acp_agents": {
    "hermes": {"exe": "C:/Tools/Hermes/hermes-acp.exe", "mode": "stdio", "model": "<YOUR_HERMES_MODEL_ID>"},
    "opencode": {"exe": "C:/Tools/OpenCode/opencode-cli.exe", "mode": "acp", "model": "<YOUR_OPENCODE_MODEL_ID>"}
  }
}
```

```powershell
python -B scripts/dispatch.py --check hermes
python -B scripts/dispatch.py --check opencode
```

| 诊断 | 排查方法 |
|---|---|
| `invalid_settings` / `missing_acp_launcher` | 前者检查配置、路径格式和启动模式，后者检查文件是否存在 |
| `unsupported_acp` / `acp_protocol` | 核对 ACP v1、启动参数和响应结构 |
| `missing_model_option` | 会话或切换回执缺少 `model` 项，检查客户端版本 |
| `route_unavailable` | 当前模型不匹配，候选中也找不到目标 ID |
| `model_switch_failed` / `route_mismatch` | 切换请求被拒，或客户端未确认目标值。核对模型 ID 和可用权限 |

预检只建会话和核验模型，可能尝试换模。该路发题前核验失败时不会发送任务。发题后发生模型漂移或权限请求只能中止，无法撤回已发内容。提示词不能隔离工具，OpenCode 关闭会话也不保证删除历史。先核对服务费用和数据保留设置。

离线核心测试可运行 `python -B tests/test_portable.py -v`，无需客户端。三系统矩阵还会运行模拟 CLI，远程结果待确认。

### 只用反重力也可以

按 [Google 官方说明](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) 安装正式 agy CLI 并用本人的 Google 账户登录。只有桌面应用时可能缺少 CLI。支持官方默认安装目录或 PATH 中的签名版 agy.exe。

```powershell
python -B -X utf8 .\scripts\dispatch.py --check antigravity
```

若提示 missing_agy，可复制 settings.example.json 为 settings.local.json，把 agy_exe 填成完整程序路径，JSON 路径可用正斜杠。invalid_google_signature 或 auth 时检查官方签名、登录方式和网络，不关闭安全检查。无需 API 反代。[官方后台模式](https://antigravity.google/docs/cli/headless/)

### 只用 DSH 也可以

先通过 [DeepSeek Harness 官方项目](https://github.com/deepseek-ai/deepseek-harness) 安装并配置你自己的模型服务。需支持 `dsh --profile acp`。图形客户端登录不一定能供 ACP 使用。若依赖本地网关，网关要开着。

1. 在技能目录中，若没有 settings.local.json，复制 settings.example.json 为该文件。已有配置只改对应字段。Windows 桌面版 0.4.0-alpha.2 用户在列路由前先填 `dsh_launcher`，例如 `C:/Apps/DeepSeek Harness/resources/runtime/cli/bin/dsh.cmd`，替换成可信安装目录的绝对路径。npm 默认布局可留空。
2. 运行 `python -B -X utf8 .\scripts\dispatch.py --list-routes`。命令创建并关闭本地 ACP 会话，不发题。列表请勿外传。把确认过计费方式的一整对值填入 dsh_route，替换下面的示例名。
3. 运行 `python -B -X utf8 .\scripts\dispatch.py --check dsh`。看到 preflight_ok 表示候选中存在这个组合。派发时再次确认实际选中项。无法确认就停止。

```json
{
  "agy_exe": "",
  "dsh_launcher": "",
  "dsh_route": ["你的服务商ID", "你的模型或路由组ID"]
}
```

[桌面版反馈 #3](https://github.com/lten44/dagua-agent-team/issues/3) 中的 Electron 启动器只按固定模板识别，不执行批处理。若报 `dsh_launcher`，检查安装根目录的 `DeepSeek Harness.exe`、`resources/app.asar` 和上述启动器。文件布局检查不能证明来源可信。保留原 Node 启动器、标准 npm 布局及兼容 ACP 的官方 dsh.exe。新模板仅做过合成测试，社区报告了客户端握手，真实桌面版端到端待验。不要填密钥。

## 4　第一次真跑

这一步会使用实际账户额度。只配置了一方时请明确说只用哪一方。复制到 Codex 对话即可。

**并行验算**

> 使用 $dagua-agent-team 并行派工。反重力计算 25fps 下 6秒13帧共多少帧。DSH 找出 4、11、19、8 中严格大于 8 的数并求和。请你独立验算，报告各自结果、时间和有没有重叠。额度不足立即告诉我。

验收答案为 163 帧和 30。若只出一份结果，先检查失败的那一路。

**开发评审**

> 使用 $dagua-agent-team，让反重力从用户操作角度找反例，DSH 根据我附上的脱敏代码检查边界条件。你验证它们的意见，先别改代码。

**视频盲审**

> 使用 $dagua-agent-team，只让反重力盲审我指定的这条视频，允许提交该片的画面和原声。不要给它剧本和我的反馈。先做一次省额度初审，不追加复查。请保留原报告并用原片核对重要时间码。

视频需要 [FFmpeg 和 ffprobe](https://ffmpeg.org/download.html) 以及 libx264。仅画面可说“只发画面，禁止发送声音”。脚本支持 5 分钟以内的常见短片，细节和本地准备入口见 SKILL.md。不同账户、模型和 CLI 版本的媒体支持会有差异。

## 5　调用关系和费用边界

```mermaid
flowchart LR
    U[用户] --> C[当前主助手拆分任务]
    C -->|当前会话支持时| S[原生子代理]
    C -->|实验性文本| X[Claude Code 或自选 ACP]
    C -->|文本或授权的成片| A[Antigravity CLI]
    C -->|文本| D[DSH ACP]
    A --> V[主助手核对证据]
    D --> V
    S --> V
    X --> V
    V --> R[采纳意见和未验证项]
```

视频审片每段首轮 2fps，额外复查默认共 1 次。需要节省时可选 0 次。看不到额度会停止提交。账户百分比变化可能包含其他活动。原片和副本请放在仓库外，画面和口播里的身份信息不会自动打码。详见 [安全说明](SECURITY.md)。

- 只转发原始 ZIP。安装后目录可能有个人配置、运行记录和任务残留，不要重新打包转发。
- 预检可能访问服务方查询登录。脚本不购买积分，不自动换付费线路。账户自身的超额扣费、服务商内部路由和计费规则仍然生效。客户端返回的额度告警只在任务运行时处理。
- 异步等待只在本轮命令运行时有效。任务提示限制助手用途，不构成操作系统安全沙箱。先用合成数据试，不要提供密码、客户隐私、未公开素材或无权外发的代码。
- 本包不会自动改你的业务项目。卸载前先按 [项目指南](PROJECTS.md) 查看记录、决定是否保留或清理，再把技能目录移出宿主扫描位置，保留个人配置与报告。

## 6　常见问题

| 现象 | 下一步 |
|---|---|
| `set_dsh_route` | 按第三节选择一对路由值，再运行单路检查 |
| `route_mismatch` | 客户端确认结果与配置不符，本次不发题。检查 ACP 版本和路由 |
| `quota_unverified` | 官方用量查询未能确认余额。先核对登录和客户端版本 |
| `review_incomplete` | 检查报告和请求记录，只采纳有证据的区间 |
| `unexpected_tool` | 文本任务出现工具事件，已停止。检查客户端权限与日志 |

[更新记录](CHANGELOG.md) · [参与测试](CONTRIBUTING.md) · [许可证](LICENSE)
