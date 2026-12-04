# 2026-12-04：CPython 3.11 开发材料顺序筛选

用户选择软件方向并授权本轮筛选、真实需求核查与四格开发验证；无 GPU 或模型调用。按[筛选合同](../review/2026-12-04-cpython-screen-protocol.md)从固定入口顺序审查，见两个初步独立候选后停止，共计 3 个顶层条目。注意合同制定前已看到段落开头，**不是盲筛或未见留出**；本次从已有曝光材料顺序继续，不宣称选择前未看过。

## 固定入口与来源

[CPython v3.11.0 原始更新说明](https://github.com/python/cpython/blob/deaf509e8fc6e0363bd6f26d52ad42f976ec42f2/Doc/whatsnew/3.11.rst)中 Python API 的 Porting to Python 3.11 主节，原始文件行 1845 起；2026-12-04 11:17（Asia/Shanghai）下载标签文件，SHA-256 `85b4e5e58276416e853db92d7bda0c5aa1259d1cb4f1a063a84a01ab1182b62e`。`git ls-remote` 的标签对象 `968953dcd8930880a3e9c5302b6892a5a0836c14`，解引用 commit `deaf509e8fc6e0363bd6f26d52ad42f976ec42f2`；未将标签文件与 commit URL 的字节另行比对。原始快照在 `runs/cpython-version-feasibility-20261204/source/cpython-v3.11.0-whatsnew.rst`，Git 忽略、外部备份未核。源码和文档的具体使用／分发须按 Python 许可核查，本记录仅归纳并链接，不代表已核全部用途。

## 表：同一调用是否成功

每个输入在两个版本使用相同调用，以不抛异常为成功。下表是筛选预期而非执行结果，3.10、3.11 的补丁构建、文件和警告设置必须固定；官方文本和源码不替代四格执行。

| 序号／原始条目 | 同答输入及暂定参照 | 异答输入及暂定参照 | 筛选判定、来源和缺口 |
|---|---|---|---|
| 1：文件打开模式 `U`，bpo-37330 | 已存在且可读文件，`open(path, 'r')`：两版预计成功 | 同文件，`open(path, 'rU')`：3.10 预计成功并可能警告；3.11 预计 `ValueError` | **候选 1**。固定说明记载 3.11 移除；[上游 issue](https://github.com/python/cpython/issues/81511)记载变更，[实际维护者问题](https://github.com/cucumber/gherkin/issues/125)报告 3.10 警告、3.11.4 的 `ValueError`。文件存在及警告过滤影响结果，尚未执行。 |
| 2：AST 位置校验，gh-93351 | 有效位置的 AST 编译预计两版成功 | 无效位置在 3.11 文档说明报 `ValueError`，具体 AST 在 3.10 能否成功尚未建立 | **unknown，不计候选**。[上游 issue](https://github.com/python/cpython/issues/93351)及固定说明支持新增验证，但尚无对所构造具体输入在旧版本表现的可靠参照；不是证明不存在配对。 |
| 3：`loop.set_default_executor` 类型限制，bpo-43234 | 在未关闭的默认事件循环中传 `ThreadPoolExecutor`：两版预计成功 | 传 `ProcessPoolExecutor`：3.10 预计接受并发弃用警告，3.11 预计 `TypeError` | **候选 2**。不同变更／模块；固定说明载明限制，[3.10.12 实现](https://github.com/python/cpython/blob/v3.10.12/Lib/asyncio/base_events.py)对非线程池发警告而保存，[3.11.15 实现](https://github.com/python/cpython/blob/v3.11.15/Lib/asyncio/base_events.py)检查类型并抛异常。需固定 warnings 过滤及关闭 executor／loop，尚未执行。 |

达到两个初步候选后停止，不继续查看段内后续条目；不代表两条独立性经外部认证，更不能估计总体比例。候选 2 的具体源码来自指定补丁标签，仍需检查本地构建是否同源。候选 1 的自然问题关注 3.11 兼容及 `ValueError`，不是用户原先要求同答／异答配对；`r` 是研究者构造的开发对照，不是原用户原题。

## 下一步

第 1 条四格已完成，详见[执行结果](2026-12-04-cpython-four-call-results.md)：`r` 两版成功，`rU` 在本机 3.10.12 成功并警告、3.11.15 为 ValueError；无新模型数据或真实检索。原 IRS 停止条件、旧十题、380 封存与预算不变。运行现场与来源快照应安全备份，外部备份和模型／来源许可尚未确认。旧运行与复核的哈希和恢复方式见[迁移说明](../server-migration.md)及[12 月 4 日现场盘点](2026-12-04-software-version-readonly-assessment.md)。
