# Dagua Agent Team

[English](README.en.md) · **1.0.0-beta.1** · Windows · Python 3.10+ · [MIT](LICENSE)

在 Codex 里说一次需求，让反重力和 DSH 各自交一份答卷，由 Codex 核对证据、判断取舍。可以只接一方。助手通过本机官方程序工作，推理可能在云端完成，各用自己的账号和额度。

![离线演示：Codex 派工，两条模拟线路回传 163 和 30，分别验算](docs/demo.gif)

**先试离线演示。** 不需要账号，也不用配置密钥。上图是演示流程示意，真实任务需要对应客户端和自己的额度。本项目由社区独立开发。

## 1　先跑不花模型额度的自检

解压整个 ZIP。在含有 SKILL.md 的文件夹里打开 PowerShell，运行

```powershell
python -B -X utf8 .\scripts\doctor.py
python -B -X utf8 .\scripts\selftest.py
python -B -X utf8 .\scripts\demo.py
```

第一条只查环境，缺少不用的客户端可以忽略。第二条检查安全退出与回执。第三条启动两个本地模拟进程。如果看到 `PASS | verified 163 and 30`，说明离线派发与验算成功。真实登录另查。

需要 Windows、PowerShell 和 [Python 3.10 或更新版本](https://www.python.org/downloads/windows/)。脚本只用 Python 标准库。没有附带客户端、账号、视频、密钥或第三方程序。macOS 和 Linux 未适配。

## 2　安装到自己的 Codex

把包含 SKILL.md 的文件夹复制到用户目录下的 `.agents\skills\`。使用 GitHub 源码包时去掉文件夹名的分支或版本后缀，统一命名为 **dagua-agent-team**。主要文件如下

```text
%USERPROFILE%\.agents\skills\dagua-agent-team\
    SKILL.md
    README.md
    settings.example.json
    agents\openai.yaml
    scripts\dispatch.py
    scripts\blind_review.py
    scripts\selftest.py
    scripts\doctor.py
    scripts\demo.py
```

不要把 ZIP 或多套一层的同名文件夹放进去。已有同名版本时保留原目录和个人配置，先比较再更新。在 Codex 新对话中输入 `$dagua-agent-team` 选择技能。未出现时重启 Codex 并核对上述位置。[Codex 技能目录说明](https://developers.openai.com/codex/skills/)

## 3　按需接入，不用两个都装

在安装好的 dagua-agent-team 文件夹中打开 PowerShell。可让 Codex 代查环境，先发这段话

> 使用 $dagua-agent-team 做本机接入检查。只检查我已安装的客户端，不安装、不发模型请求，不显示凭据。需要我选 DSH 路由时先给我候选名称。

### 只用反重力也可以

按 [Google 官方说明](https://antigravity.google/docs/getting-started/?app=antigravity&tab=cli) 安装正式 agy CLI 并用本人的 Google 账户登录。只有桌面应用时可能缺少 CLI。支持官方默认安装目录或 PATH 中的签名版 agy.exe。

```powershell
python -B -X utf8 .\scripts\dispatch.py --check antigravity
```

若提示 missing_agy，可复制 settings.example.json 为 settings.local.json，把 agy_exe 填成完整程序路径，JSON 路径可用正斜杠。invalid_google_signature 或 auth 时检查官方签名、登录方式和网络，不关闭安全检查。无需 API 反代。[官方后台模式](https://antigravity.google/docs/cli/headless/)

### 只用 DSH 也可以

先通过 [DeepSeek Harness 官方项目](https://github.com/deepseek-ai/deepseek-harness) 安装并配置你自己的模型服务。需支持 `dsh --profile acp`。图形客户端登录不一定能供 ACP 使用。若依赖本地网关，网关要开着。

1. 运行 `python -B -X utf8 .\scripts\dispatch.py --list-routes`。命令创建并关闭本地 ACP 会话，不发题。列表是本地配置，请勿截图外传。
2. 在安装目录复制 settings.example.json 为 settings.local.json。把输出中你确认过计费方式的一整对值填入 dsh_route，例如下面的格式。示例名需要替换。已有本地配置时只改对应字段。
3. 运行 `python -B -X utf8 .\scripts\dispatch.py --check dsh`。看到 preflight_ok 表示候选中存在这个组合。派发时再次确认实际选中项。无法确认就停止。

```json
{
  "agy_exe": "",
  "dsh_launcher": "",
  "dsh_route": ["你的服务商ID", "你的模型或路由组ID"]
}
```

默认查找用户 npm 下的 dsh.cmd，支持官方桌面版生成的 Node 启动器及标准 npm 布局。出现 dsh_launcher 可用 `Get-Command dsh.cmd` 查找自己的可信启动器并填绝对路径，也支持兼容 ACP 的官方 dsh.exe。no_acp_routes 或 route_unavailable 时核对客户端版本和路由格式。不要填密钥。此包没有为所有 DSH 版本做兼容保证。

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
    U[用户] --> C[Codex 拆分任务]
    C -->|文本或授权的成片| A[Antigravity CLI]
    C -->|文本| D[DSH ACP]
    A --> V[Codex 核对证据]
    D --> V
    V --> R[采纳意见和未验证项]
```

视频审片每段首轮 2fps，额外复查默认共 1 次。需要节省时可选 0 次。看不到额度会停止提交。账户百分比变化可能包含其他活动。原片和副本请放在仓库外，画面和口播里的身份信息不会自动打码。详见 [安全说明](SECURITY.md)。

- 只转发原始 ZIP。安装后目录可能有个人配置、运行记录和任务残留，不要重新打包转发。
- 预检可能访问服务方查询登录。脚本不购买积分，不自动换付费线路。账户自身的超额扣费、服务商内部路由和计费规则仍然生效。客户端返回的额度告警只在任务运行时处理。
- 异步等待只在本轮命令运行时有效。任务提示限制助手用途，不构成操作系统安全沙箱。先用合成数据试，不要提供密码、客户隐私、未公开素材或无权外发的代码。
- 本包不会自动改你的业务项目。撤回安装时关闭相应任务，把本技能目录移出 Codex 的扫描目录，保留自己的配置和报告。

## 6　常见问题

| 现象 | 下一步 |
|---|---|
| `set_dsh_route` | 按第三节选择一对路由值，再运行单路检查 |
| `route_mismatch` | 客户端确认结果与配置不符，本次不发题。检查 ACP 版本和路由 |
| `quota_unverified` | 官方用量查询未能确认余额。先核对登录和客户端版本 |
| `review_incomplete` | 检查报告和请求记录，只采纳有证据的区间 |
| `unexpected_tool` | 文本任务出现工具事件，已停止。检查客户端权限与日志 |

[更新记录](CHANGELOG.md) · [参与测试](CONTRIBUTING.md) · [许可证](LICENSE)
