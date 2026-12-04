# 2026-12-04：软件版本问答只读可行性评估

用户要求按既有计划持续推进、记录和推送。当前单版本 IRS 短问按预定门槛仅 1/4 通过，继续暂停短答提取后合并及多规则采集，不围绕两题调提示。项目内知情复核已接收，独立评审不是继续知情开发的自动前提；旧评分和严格摘录 unknown 边界不变。

## 可行性线索，不是选题或实验

软件版本可以把缺失条件具体化为运行时版本；若固定输入和执行环境，同一调用的返回值或异常有机会作为可重放参照。但执行结果只证明指定构建、平台和输入上的观察，不自动证明官方文档完整、所有补丁版本一致，或模型引用支持其每个命题。版本不明时应预先限定可能版本集合，避免将两个观察推广到所有版本。执行差异也未必等于用户需要的答案差异：须事先定义任务、输出等价和异常判定。

本次仅浏览官方材料以评估线索：[Python 3.10 datetime 文档](https://docs.python.org/3.10/library/datetime.html#datetime.datetime.fromisoformat)说明其 `datetime.fromisoformat` 接受的格式范围；[3.11 文档](https://docs.python.org/3.11/library/datetime.html#datetime.datetime.fromisoformat)说明 3.11 的支持范围发生变化并列出限制。这里没有固定具体输入、构造题目或执行跨版本调用，不能据此声称已得到同答／异答样本。该 API 已因本次审查而暴露，未来不得当作未见留出材料。

[Python 官方许可说明](https://docs.python.org/3/license.html)称软件和文档适用 PSF License Version 2，特定文档代码示例另有双许可；实际复制、修改、分发须逐项检查适用文本和保留声明，本次未保存或分发文档原文，也未完成具体用途的权利判断。官方网页可能随补丁更新，未来需记录精确版本、获取时间、来源字节与哈希，必要时使用固定发布标签；链接本身不是不可变快照。

## 环境和继续条件

系统 `/usr/bin/python3.10 --version` 为 3.10.12，项目已有 `/large_disk/wf/miniconda3/envs/kba-rag/bin/python --version` 为 3.11.15；本次只查版本，不执行候选行为，也未确认可迁移、构建来源、完整依赖或隔离。PATH 未发现 `python3.11`，不能因此误称该解释器不存在。Docker 命令存在不代表守护进程、镜像或权限可用。

结论：**值得继续做协议级可行性设计，尚不能声称具备可靠跨版本数据集或可执行参照。** 已写[选择材料前协议草案](../review/2026-12-04-software-version-protocol-draft.md)，列出研究问题、版本集合与补丁版本、环境来源和隔离、输入与输出／异常判定、文档与可执行结果冲突处理、同答／异答及 unknown、来源与许可、参照封存、暴露与留出、预算和停止条件。需要先决定是否能以足够多的独立 API／变更构成有意义的规则单位，避免同一变更的变体伪装成独立样本；不能因为执行容易就假设数据规模或研究新颖性成立。协议和门禁尚未冻结，未选择实验材料、未放行模型调用或多规则采集。

## 现场、保存与恢复

本次未调用模型或 GPU、未执行候选软件行为、未读取 380 正文、未新建运行现场。Git 可保存本文及交接说明，不含忽略的运行、复核和来源快照，也不含模型和 Conda 环境。以下路径存在，外部备份、迁移、来源和模型具体权利仍未核实；不覆盖重跑：

| 现场 | 本次只读文件 SHA-256 |
|---|---|
| `runs/answer-change-three-route-interface-v1/seal.json` | `43e2db0b0c8f33555ed233ea0ea057cbb90f5bb1015b821840617be155566e73` |
| `runs/answer-change-structured-v2-interface-dev/seal.json` | `b02bcc880e8bbb1dc71af2512d87d9066012c4e867ff2b17c4181a86e6a8decd` |
| `runs/answer-change-single-version-diagnostic-v1/seal.json` | `06477a91ab56896a60b65aa437c22d7c9e3a656f989d09921132bcc86a64a75d` |
| `runs/answer-change-irs-review-intake-v1/review.json` | `a33e0cda8438692a1acb2c8b1a1ea6925c6f8e4e59e9bfd2ca2ab880f11dea8a` |
| `runs/answer-change-irs-review-intake-v1/seal.json` | `a259d014f3e728850b453c3e78a748e77434f13693b7f0d8990e14d16ab7d98a` |

哈希只核对所列文件，不证明完整现场或已备份。IRS／SEC 快照目录存在，`python3 scripts/check_migration_readiness.py` 的六个快照文件匹配；默认 Python 3.10 的五项依赖版本与旧包要求不匹配，模型未检查、GPU 未检查，脚本不检查新包完整性。按[迁移说明](../server-migration.md)分别恢复并核验，保护复核材料和来源，不自动上传忽略目录。旧十题暂停、380 封存、原门禁预算不变。
