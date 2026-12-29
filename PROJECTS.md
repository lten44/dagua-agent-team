# 在原来的对话里用大瓜团队

**引导测试分支** · 请解压本分支测试包，先打开 **00-START-HERE.html**，按客户端复制口令。下方 Beta 2 发布包不含本次改动。项目入口默认只预览。[权限与执行说明](PROJECTS.md#plan) · 下方旧版 dispatch.py 示例会直接调用客户端，不要当成预览执行。

> [!IMPORTANT]
> **v1.2.0-beta.2 使用提醒**　第一次请用当前会话的原生协作或离线演示。外部和混合协作仍属实验，只在隔离测试账号和独立客户端配置下用虚构资料试用。新建 Bot 或更换目录不能保证隔离已有记忆。真实调用可能消耗额度，客户端可能保留会话、日志和记忆。请勿手动删除共享数据库。
>
> 项目模式默认仅存本地元数据（可能含会话 ID），保存真实问答全文需逐轮明确同意。原生历史归宿主，客户端内能否找到或接续原会话仍需实测。退出只预览，卸载不清历史。旧版 1.0 / 1.1 测试包不含本版项目管理功能。

第一次说 **“打开大瓜团队，看看我现在能怎么协作。”** 主控先看当前会话能否委派。简单问题直接回答。需要分工时，你给目标、允许的范围和预算，主控拆题、派工、找反例并独立核对。

| 方式 | 适合 | 记录在哪里 |
|---|---|---|
| 原生 | 当前会话有委派工具，例如 Codex 子代理或 Hermes 的 delegate_task | 宿主负责。无需安装外部客户端。若宿主不提供可查历史，应事先告诉你 |
| 外部 | 已选客户端各自复核明确的文字材料 | 项目模式记录到本机。客户端可能另存历史、日志和记忆 |
| 混合 | 原生助手处理获准的工程材料，外部助手只收必要文字 | 两部分分开归属。项目索引不抓取原生聊天或客户端数据库 |

只要原生协作可以说：“只用当前会话的原生委派。一位算 25 帧每秒下 15 秒应有几帧，另一位核对‘春天来了’和‘春天来’差在哪。你收齐再验算。” 预期 375 帧和缺少“了”。宿主本身可能计费。原生工具不可用时不要假装已委派。

## 一条命令体验两轮协作

在有 SKILL.md 的目录运行。需要 Python 3.10+，macOS / Linux 可用 python3。

```sh
python -B scripts/team.py tour
```

它在独立的 demo 项目中运行两个固定的本地模拟助手。首轮 163 / 30，续接原模拟会话后各加 1，得到 164 / 31。两轮都应出现 demo_verified 和 passed 为 true，最后 tour_complete。演示保存合成题目和回答、归档并列出清理预览，**不会删文件，不连接真实客户端**。它证明本地流程，不代表模型具备记忆能力。只看菜单运行 `python -B scripts/team.py`，不想留下项目记录用 `python -B scripts/demo.py`。

## 查记录和续聊

以下用 soda 举例。正常使用可让主控代办，不用记命令。每个项目用一个短名称，仅含中文、字母、数字、下划线或短横线。不要填写路径或客户隐私。一个项目同一时间运行一批任务，批内可并行。

```sh
python -B scripts/team.py list
python -B scripts/team.py init soda
python -B scripts/team.py demo soda
python -B scripts/team.py status soda
python -B scripts/team.py demo soda --continue-from RUN_ID
```

把 RUN_ID 换成第一轮的 run_id。status 可在新终端或重启主控后查询。模拟与真实任务不能接续彼此。不要把 demo 项目当实际业务项目。项目记录与技能安装目录分开，更新技能不会迁移旧历史。使用同一台机器、同一系统用户和同一用户目录。远程环境、容器及不同 Bot 可能指向不同目录，也可能共用同一目录，请先核对。

- `~/.dagua-agent-team/projects/soda/project.json` 是项目索引。Windows 下 ~ 对应当前用户主目录。请用私人目录，不要放在公开同步盘。项目名不提供访问控制。
- `runs/<run_id>.json` 存起止时间、主控和助手、标题、轮次、状态、错误码、可用的路由摘要、工作目录和客户端返回的会话 ID。任务开始及结束都会打印路径。收到答案只证明已回收，内容仍要由主控验收。费用未知时只标记未知。
- `work/<run_id>-<助手>` 是普通项目任务的独立目录。保留会话时用 `work/sessions/<本地索引>/workspace`，绑定文件在它旁边。不会把现有工程目录交给助手。
- 默认不存真实题目和回答全文，命令输出仍含回答。每轮单独批准后才加 `--save-text` 保存明文。查询使用 `python -B scripts/team.py status soda --run RUN_ID --show-text`。只有私人终端核对客户端历史时才加 `--show-session-id`。记录中的 ID、索引、项目路径和全文都不要外发。
- 旧版直接执行 dispatch.py 的行为保留。旧版手动保留的会话仍按 [原说明](SESSIONS.md) 在原安装位置使用。不自动导入、改写或删除旧目录。没有保存过的历史不能恢复。

## 真实外部试用，需先确认权限和费用

只适合文字核算、原文校对、方案反例。助手不能通过工具打开本机文件、图片或视频。粘贴经过批准的原文即可，不用主控先概括。工具约束不能替代客户端沙箱。视频盲审仍使用独立的授权入口及其报告目录。

<a id="plan"></a>

### 测试版 · 先预览再决定

项目模式 `team.py run` 默认只生成计划，连探测也不会自动启动客户端。用短名称创建项目需要先得到同意。仅在隔离测试账号内操作。预览会在本地显示目标、模型设置、任务字数、记录范围和费用未知等信息。目录、任务正文和模型线路不要贴到公共渠道。

1. 以下命令首次运行只返回 `awaiting_approval`。核对主控、收件人、权限、费用、保存方式，私下查看准确外发文字可追加 `--show-payload`（会在终端显示原文，客户端协议还可能传递工作目录与会话标识）。
2. 只有已获用户明确授权且核对客户端工具、隔离账号和费用后，才可用同一输入和参数去掉 `--show-payload`，加 `--permissions-checked --approve-plan 本轮plan值`。每轮独立确认。参数、文本、配置或项目运行列表变化后需要重新预览。拒绝就停在预览。摘要不认证操作者，也无法发现客户端内的账号变化。旧 dispatch.py、审片与原生入口各有自己的权限边界。
3. `submitting` 仅表示尝试，`sent` 表示本地管道已写入，远端状态未知。Claude 的 communicate 无单独写入回执，可能直接从尝试变为收到结果。`received` 需主控另行核验。收到错误或状态不明时不自动重投。

**English** · Each project run starts with a local preview, including probes. Check recipients, account isolation, tools, cost and data. Use `--show-payload` privately for the exact text. Only with explicit user approval repeat identical input without that switch and add `--permissions-checked --approve-plan DIGEST`. The digest checks changes, not user identity. Legacy commands run directly. A local write does not confirm remote receipt. Verify replies independently.

以下假设当前主控 ID 为 lead，已在 settings.local.json 配好名为 reviewer 的自选 ACP 助手。请按自己的情况替换，不得派给主控或其别名。运行命令时按原规则使用 --host-alias 和逐个 --allow。第一行仅握手，不创建 ACP 会话，也不证明登录或模型可用。--check 仍可能在客户端留下空会话。

```sh
python -B scripts/team.py run soda --host lead --allow reviewer --probe reviewer
echo '{"reviewer":"Remember 39 for this conversation."}' | python -B scripts/team.py run soda --host lead --allow reviewer --title seed --keep-session
echo '{"reviewer":"Add 4 to that number."}' | python -B scripts/team.py run soda --host lead --allow reviewer --title verify --continue-from RUN_ID
```

逐行先预览，再按上方步骤批准执行。最后一行的 RUN_ID 使用第二行执行后实际任务的编号，不能用探测编号。预期 43。多路接续时只选明确授权、上轮成功的助手，任务键与名单一致。拒绝跨项目、跨主控、已被后续发题取代的旧轮次和不匹配的模型或目录。失败不会静默新建。客户端自身的路由、权限、登录和历史保留政策仍需本人核对。更换账户后不要接续旧绑定。

| 本地状态 | 能做什么 |
|---|---|
| bound | 自选 ACP 显式保留了绑定。收到 received 后才能尝试续聊，仍取决于客户端 |
| id_only | 可在本地核对 ACP 或 DSH 返回的 ID。不能据此保证客户端界面可搜或可续 |
| persistence_disabled / unknown | Claude 专用入口关闭会话持久化。反重力等未提供可验证定位时，仅有本地任务记录 |

内置反重力、DSH 和 Claude 文本入口在 Windows 上可用 team.py run 留项目记录，不使用 --keep-session 或 --continue-from。普通记录不保证第三方客户端显示标题，也不能把客户端对话自动收进主控。真实留存、额度、原生标题和召回均需实测。

## 停止、退出和卸载

| 你想做什么 | 在 python -B scripts/team.py 后面加 | 影响 |
|---|---|---|
| 看进度 | status soda | 只读，running 加锁可能是正在执行，也可能是异常中断 |
| 停止本轮 | stop soda RUN_ID | 请求本地执行进程停止，回读 status 核对。不能撤回已发内容、保证远端停止或退款 |
| 退出前看看 | exit soda | 预览本地清单，默认保留，不停止运行中的任务 |
| 暂时收起来 | archive soda | 禁止新派工，保留索引和工作目录 |
| 恢复使用 | reopen soda | 重新允许派工，不发题 |
| 看清理范围 | clean soda | 只预览文件和字节数，已归档且无阻断时给出清单校验值 |

查看精简进度用 `python -B scripts/team.py status soda --brief`。每路只列运行号、助手、执行与回执状态、费用是否已知等，不输出任务原文、路径、标题或客户端会话 ID。模拟结果单独标注。旧记录没有送达证据时显示 unknown。

停止后运行 `python -B scripts/team.py status soda --run RUN_ID` 核对每一路。升级前请用发起任务的版本结束在跑的任务，不混用两个版本控制同一轮。

- `stop_requested` 表示已发出本地请求，`already_requested: true` 表示已有请求。只有助手事件里的 `stopped_locally` 证明该路本地执行已中止。已完成的助手可能正常返回。
- `stop_readback_failed` 返回非零，表示发出后无法核对状态。请稍后只查状态，不重复派工或自动重发停止请求。远端停止及计费仍未确认。
- `not_running` 或 `stop_unavailable` 时先查状态，任务可能已结束、正在收尾或异常中断。持续报存储错误时请检查占用及权限，保留锁和记录。

**清理不可撤销。** 核对项目名、明文记录、会话关联及工作目录，先备份需要的资料。只有用户批准这次具体清单，才可运行 `python -B scripts/team.py clean soda --apply PREVIEW_TOKEN`，把占位符换成刚才预览的 token。它只能清理该项目已登记的本地记录、绑定和空目录。清理后将无法再通过该索引续聊。校验值只防止误操作，不等于授权。忙碌、链接、未完成绑定、清单改变或未知内容都会阻断。请先核查，不要递归强删或强制解锁。清理不是文件系统事务，若被权限或占用打断，请保留剩余文件和备份。

卸载技能不会自动清理用户目录。先逐项目决定保留、归档或清理，再用宿主原有方式卸载。**本工具不删共享数据库、不清空记忆、不重置配置或账号。** 客户端历史只能由本人核对对应 ID、时间和目录后，通过客户端官方入口自行管理。没有可信定位时宁可保留。异常中断可能留下锁和客户端进程，先核实运行情况，不自动重发。
