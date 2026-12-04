# 换服务器恢复与每阶段交接

本文件说明如何恢复当前研究，不把仓库视作全部数据的备份。路径以所检出的项目根目录为基准。状态以最新 [AGENTS.md](../AGENTS.md)、Git 提交、实际运行目录及用户消息为准；本文中的硬编码路径和包名针对 2026-11-30 的六次调用开发包，未来包应另记自己的要求。

## Git 中已有和没有的内容

Git 包含交接、研究计划、代码、测试、环境说明、部分历史归档、当前开发包的计划和清单；是否实际推送以 Git 状态和远端为准。`runs/` 整体被 `.gitignore` 忽略，**不随 clone 迁移**；其中可能有来源快照、未完成运行、封存及评审材料，不应假设 Git 已备份这些内容。模型权重、Conda 环境、显卡和驱动也不由仓库提供。

2026-12-04 asyncio 开发例的四份官方文档／源码快照和四次 CPU 运行在 `runs/cpython-asyncio-feasibility-20261204/`，不随 Git 迁移；来源 SHA-256 见[执行前计划](review/2026-12-04-asyncio-four-calls.md)，seal SHA-256 `4da813c99cd92fa16c554ad96406349354adb2b8d0bb68a0da7e3a7ec0ea6f25`。备份、迁移与来源用途未核；安全恢复完整目录后执行 `python3 -B scripts/verify_cpython_asyncio_dev.py` 核对来源、计划和原始输出，不覆盖或重跑四格。检查不认证文档语义、来源真实性或整个运行环境；系统 Python 和 Conda 构建在仓库外。

2026-12-04 软件版本 CPU 开发例的来源及四次运行在 `runs/cpython-version-feasibility-20261204/`，不随 Git 迁移。完整目录包含官方来源快照和原始输出，原始来源 SHA-256 与运行 seal 见[结果记录](records/2026-12-04-cpython-four-call-results.md)；备份位置、迁移和来源用途未核。保留已有现场，在安全恢复后执行 `python3 -B scripts/check_cpython_evidence_inputs.py` 核验两版文档锚点及已有四格原始输出，另核对更新说明快照 SHA-256；该检查不验证完整运行环境、文档语义或来源真实性，不重新运行四格。系统 3.10.12 与 Conda 3.11.15 不在 Git 中，其构建和依赖同样需要另行核实和处理。

2026-12-02 新增独立的两次结构化提示修订运行，完整目录为 `runs/answer-change-structured-v2-interface-dev/`，seal 哈希和核验见[结果记录](records/2026-12-02-structured-v2-dev-results.md)。它与六次调用目录均需逐项决定并单独安全备份，不在 Git 中；当前备份与迁移权限未核实。恢复时在对应清单、源码、模型与项目环境匹配后用 `/large_disk/wf/miniconda3/envs/kba-rag/bin/python -m scripts.answer_change_structured_v2_dev verify` 核验，若路径迁移先处理下文的旧机路径假设，不覆盖已有运行。原只读迁移脚本不盘点此新目录，也不检查它的 seal。

2026-12-02 [四次单版本诊断](records/2026-12-02-single-version-diagnostic-results.md)已完成，计划和清单在 Git，完整运行目录 `runs/answer-change-single-version-diagnostic-v1/` 被忽略，应经授权安全单独保存、不覆盖；seal 的 SHA-256 为 `06477a91ab56896a60b65aa437c22d7c9e3a656f989d09921132bcc86a64a75d`。完整运行可在环境和模型路径匹配后用 `/large_disk/wf/miniconda3/envs/kba-rag/bin/python -m scripts.answer_change_single_version_diagnostic verify` 核验；部分现场无完整 seal，先检查不重跑。旧只读迁移脚本不检查此新包或运行目录。

2026-12-02 已接收[项目内知情输入复核](records/2026-12-02-irs-informed-input-review.md)：`runs/answer-change-irs-review-intake-v1/` 现存在，包含消息中 JSON 的转录副本、seal、已关联旧回答及空的第二阶段模板，并非独立盲评。该目录不在 Git，含暴露信息；应在有权的安全介质整体保存并核对记录中的哈希，外部备份与迁移权限尚未核实。用户桌面原文件本机不可访问，不能称转录副本与原文件字节一致。恢复前保护已有目录，第二阶段接收按复核指南及现有 seal 验证，不覆盖或重新封存已有现场；不要为迁移读取 380 正文。

2026-11-30 核查时，IRS 和 SEC 两套来源快照各有三个文件，分别在 `runs/answer-change-irs-source-snapshot-v1/` 和 `runs/answer-change-sec-source-snapshot-v1/`；总大小约 732 KiB。原始网页未提交 Git，来源用途和再发布边界仍需分别判断。六次调用目录 `runs/answer-change-three-route-interface-v1/` 及真实 IRS 评审接收目录 `runs/answer-change-irs-review-intake-v1/` 当时都不存在；日后可能改变。`runs/` 中其余数据可能包括受限或封存材料，不为迁移而读取 380 题正文，也不自动公开或上传整个目录。

## 离开旧服务器前

1. 检查 `git status --short --branch`，把已获授权且可提交的代码、协议、配置、记录、非敏感清单提交并推送；用 `git log -1 --oneline` 记录提交。不要把访问凭据、个人资料、禁止分发的原文或封存正文加入 Git。私有 Git 也不自动满足来源权利要求。
2. 确认需要保留的被忽略产物：上述两套快照；若存在，保留六次调用的**整个**运行目录（包括部分输出）和真实评审接收／封存目录；其他需要重放的旧实验根据各自记录逐项决定。受限或个人信息按适用授权安全保存，不要把接收目录不存在当作已完成备份。记录各产物备份位置、存在性、哈希或既有 seal，以及能否迁移；敏感路径和身份不要公开提交。
3. 在有权限的安全介质上单独备份所需目录，并记录或校验备份完整性。仅两套公开来源快照的示例（先在项目根目录执行，替换成自己的**非仓库内**安全备份路径）：

   ```sh
   tar -czf /path/to/private-backup/source-snapshots.tar.gz runs/answer-change-irs-source-snapshot-v1 runs/answer-change-sec-source-snapshot-v1
   sha256sum /path/to/private-backup/source-snapshots.tar.gz
   ```

   此例不备份模型、评审、其他运行或任何封存题目；存档哈希用于转移前后比对。备份和转移具体内容前须确认有权存储与使用。不要覆盖已存在的运行目录；如目标存在，先停下核查。
4. 保存模型取得途径和相同文件：当前模型清单见 [manifest.json](review/2026-11-30-three-route-interface-v1/manifest.json)，另有旧 [7B 基础清单](review/2026-11-25-answer-change-7b-development-v1/manifest.json)。权重很大，模型的使用、转移和许可需自行核实；哈希相同才能视为清单中同一组文件。

## 在新服务器上

1. 克隆仓库，检查提交，再让新会话读 [AGENTS.md](../AGENTS.md)。用 [environment.yml](../environment.yml)、[requirements.txt](../requirements.txt) 和 [环境说明](environment.md)准备环境；固定版本不是跨硬件兼容性的保证。`configs/local.env` 和一些历史说明含旧机绝对路径，不能直接当成新机配置。
2. 经授权将备份恢复到项目根目录下原相对路径；恢复前确认对应目标不存在，避免覆盖现场。两套来源快照恢复后运行：

   ```sh
   python3 scripts/answer_change_irs_source_snapshot.py verify
   python3 scripts/answer_change_sec_snapshot_verify.py
   ```

   这些重放只检查保存字节和规范化匹配，不是独立法律复核或来源真实性认证。缺少原快照时应标明不可重放；重新下载是新的来源获取，不能直接冒称同一原始字节。
3. 当前六次调用运行器读取的旧机模型路径是 `/large_disk/wf/研究代码/RAG/OpenDecoder/checkpoint/Qwen2.5-7B-Instruct`，且清单检查模型文件哈希和 `torch`、`transformers`、`tokenizers`、`accelerate`、`safetensors` 版本。使用新环境的 Python，在项目根目录运行只读检查：

   ```sh
   python scripts/check_migration_readiness.py
   python scripts/check_migration_readiness.py --model-dir '/path/to/Qwen2.5-7B-Instruct'
   ```

   第二条完整哈希模型，可能耗时数分钟；`missing`/`mismatch` 需要处理，`not_checked` 不代表通过。`path_matches_runner` 为 false 时，即使模型字节相同，原运行器仍会使用清单中的旧路径；如确有权限，可在旧路径提供指向相同文件的链接并以**旧路径**重新核查。无法使用旧路径时，应在新版本中显式适配路径、生成新的清单并保留旧包与暴露记录，不能手改旧清单、绕过核验后称原包一致。旧的绝对 Conda 路径仅用于示例；新机使用通过版本检查的 Python。
4. 检查 `nvidia-smi`、CUDA、bf16 和显存。只读迁移脚本不检查 GPU、tokenizer 实际渲染或来源许可，也不自动放行采集。现有包需要一个可见 GPU、至少 18 GiB 空闲显存；设备须实际空闲。条件满足且运行目录不存在后，再按[当前用户运行说明](review/2026-11-30-three-route-interface-v1/README.md)执行，若 Python 位置不同则使用新机经核验的 Python。若运行目录已存在，先核验现场，不删除或重跑。

## 之后每个完成阶段的交接要求

在记录和 `AGENTS.md` 中写清：完成与未完成事项；确切代码、计划、结果与清单位置；Git 提交／推送情况；使用的模型、依赖、设备和必要的路径假设；运行命令、参数、实际消耗、停止条件和验证结果；未运行、失败、unknown 与研究边界。分别指出 Git 包含哪些产物、哪些在忽略目录或外部介质、各自哈希／seal 与安全备份位置是否已落实，以及恢复／核验步骤。尚未备份或许可未确定就如实标注，不写成已经迁移。推送后核对状态；无法推送时记录本地提交及原因。

这些要求不改变原研究门禁：旧十题暂停、380 正文封存，不擅自拟合、重训或读取封存内容。恢复工具和校验只证明所检查部分，没有替代独立复核或确认实验。
