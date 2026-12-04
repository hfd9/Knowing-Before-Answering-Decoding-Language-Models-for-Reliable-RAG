# asyncio 设置默认执行器：四格 CPU 检查前方案

用户要求优先核查第二个已暴露候选，暂缓模型，分别审阅固定版本文档后用执行核验。问题限定为：在新建且未关闭的默认事件循环中，指定对象构造成功后，调用 `loop.set_default_executor(executor)` 这一操作是否正常返回；不提交任务，不判断之后任务能否运行，也不把弃用警告当异常。

## 文档及源码，执行前

固定标签的 [3.10.12 文档](https://github.com/python/cpython/blob/v3.10.12/Doc/library/asyncio-eventloop.rst)称执行器应为线程池，并称自 3.9 起非线程池会触发错误，同时又说必须是线程池；[3.11.15 文档](https://github.com/python/cpython/blob/v3.11.15/Doc/library/asyncio-eventloop.rst)说必须是线程池并标注 3.11 的变化。仅文档下，两版均支持线程池的规则；非线程池旧版也有 3.9 起报错的说法，不能据此声称文档支持“旧版设置成功、新版失败”的异答。两版的规范要求与实际实现是否如此须分开；这些语句本身未保证任何运行环境下实际调用成功或失败的异常类型。

与此不同，[3.10.12 上游实现](https://github.com/python/cpython/blob/v3.10.12/Lib/asyncio/base_events.py)对非线程池发弃用警告后设置，[3.11.15 上游实现](https://github.com/python/cpython/blob/v3.11.15/Lib/asyncio/base_events.py)对非线程池抛 TypeError。这是源码层参考，不能证明本机发行版构建的内容完全等同上游标签。目标是验证这一差异，并记录它与文档层的关系，不为制造异答删掉旧版文档。

## 四个一次性调用

两种输入是 `ThreadPoolExecutor(max_workers=1)` 和 `ProcessPoolExecutor(max_workers=1)`；均不提交任务，创建失败记 setup_error，不冒充设置调用失败。使用同一 [probe](2026-12-04-asyncio-probe.py)，新建 event loop，不设为全局 loop，使用 `-I -B`，对 DeprecationWarning 显式 default、非错误；探针退出时关闭 loop 和 executor。进程池构造可能依赖系统 IPC 和沙箱，若初始化失败如实停止或记环境失败，不将其算作模型题参照。

| 执行器 | 系统 CPython 3.10.12 | Conda CPython 3.11.15 |
|---|---|---|
| 线程池 | 预计设置成功 | 预计设置成功 |
| 进程池 | 预计设置成功，可能弃用警告 | 预计设置失败、TypeError |

同一机器解释器分别为 `/usr/bin/python3.10` SHA-256 `a2f33a6e006989270f4340528eb61f8f97366e00a5d1b602ac8672ea44fc56ae`、`/large_disk/wf/miniconda3/envs/kba-rag/bin/python` SHA-256 `e76d07e7a8997834071860bd871e2926d553445a3ed0ee761096924642d3bed0`；不能把发行版和 Conda 构建差异归因于版本单变量或推广到全部版本。四次前提交本计划、探针和运行脚本；如既有四格目录存在、文件哈希不符、超时或执行脚本失败则停止、保留现场不覆盖；保存每次 stdout、stderr、退出码和 seal。

来源快照在 `runs/cpython-asyncio-feasibility-20261204/source/`：3.10 文档 `4bfa317d1156852d8613b8841207bb376f64fc39a605932756b24699c2499e8f`、3.11 文档 `b5b59ce3fd09cced663a628eeaf6e28ec8723ac4d9cf37fa2be7df5655fc62b4`、3.10 实现 `c6eae278db516bb7330204f7117ba4f80f200879c53d04a5e1e9c1131413c4f7`、3.11 实现 `cc9ac9cf0cea307701991c275fda4d972228f6d174451ffa116800fb0fb856ca`。它们和运行现场在 Git 忽略目录，外部备份与具体分发权未核。本次无模型、GPU、后续任务或论文采集；原门禁预算、旧十题暂停、380 封存不变。
