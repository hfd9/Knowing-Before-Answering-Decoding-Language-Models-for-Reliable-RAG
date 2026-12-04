# 2026-12-04：受控软件版本问答主线收尾

记录时间与时区：2026-12-04，Asia/Shanghai。状态：review_complete。用户决定，助手记录及局部只读核查。

## 决定

用户决定结束“受控软件版本问答”作为独立投稿主线的投入，保留逐版核对答案及证据的方法。真实问题扩搜、题集建设及模型试跑停止；旧十题与 IRS 短答合并、多规则采集仍暂停，380 正文封存，原门禁预算不变。既有两个 CPython 执行对照保留为已暴露开发记录，`statistics.mode` 保留为已暴露线索，不作为留出；无新构题、执行或模型调用。

## 文献与评分判断

用户报告已核查 CircleClar 公式、提示，LibEvoBench 论文样例和作者评分源码；未定位可确认的 CircleClar 作者评分仓库，未逐条核验 LibEvoBench 数据。桌面决策表 `/Users/fan/Desktop/探究/AI生成产物/2026-12-04_软件版本方向决策/最近邻覆盖与投稿去留.md` 在本服务器不可访问，本记录依据用户消息，不称已读取或封存该文件。

助手本轮只读核查 [CircleClar 附录 D](https://arxiv.org/html/2610.20052v1#A4)：其按模型可实现参照答案集合基数定义 abstain／answer／clarify，动作得分考察是否匹配，内容评分还考察唯一答案或至少两个匹配答案，并以更严格条件考察答案集合；该参照不等于官方文档真值。核心的同答／异答与必要澄清判断已有很近工作，不能因领域变化直接称创新。[LibEvoBench 论文](https://arxiv.org/html/2606.25402v2)和[评分入口](https://github.com/JetBrains-Research/LibEvoBench/blob/main/src/eval_benchmark/score.py)有目标版本与逐项 API／参数评分；该源码指向可变 main，本轮仅局部查看版本索引与参数分类，未固定源码提交、未独立完整验证用户对评分入口的结论，也未检查全量数据。以上不证明所有已有工作完全覆盖。

用户指出可保留的评分区别是**答案归属**：旧版参照 A、新版参照 B，回答若把两者版本关系反转，则答案集合虽正确，每个版本仍错误；因此应逐版核对答案与证据，而非仅比答案集合。这是说明指标必要性的构造反例，不是模型结果；目前没有证据表明此错误在多个独立软件变更上反复出现。若未来其他工作中发现模型明确知道各版答案，却在缺版本条件下系统性反转分支，可据此重新评估；触发条件不是已观察到的事实，也不自动授权新实验。

此前用户报告 Stack Overflow 定向筛选 0/6，本项目 GitHub 定向筛选 0/12 分开，非发生率。详见[上次最近邻记录](2026-12-04-version-qa-nearest-neighbor-decision.md)和[限量筛选](2026-12-04-real-version-question-screen.md)。

## 现场和恢复

本轮只有文献网页只读访问及本记录／交接更新，没有来源网页快照或新运行现场；用户桌面文件、模型、Conda 环境及旧运行均不由 Git 备份。旧 CPython 的运行和来源在 `runs/cpython-version-feasibility-20261204/` 与 `runs/cpython-asyncio-feasibility-20261204/`，既有 seal 及恢复 verifier 见[阶段收尾](2026-12-04-software-feasibility-close.md)与[迁移说明](../server-migration.md)；本轮未重算 seal，外部备份、迁移和来源／模型权限未核。恢复时保护原目录，不覆盖或重跑，不读封存正文。
