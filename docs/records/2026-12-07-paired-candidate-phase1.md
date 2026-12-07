# 2026-12-07：公开配对数据盘点（第一阶段）

状态：review_complete。用户授权依计划逐阶段推进、分别提交推送；本阶段只读公开材料和 CPU 字段连接，不调用模型或新检索。候选是研究数据可行性，不是立题或正式验证。

## 最有希望的候选

[hyde-align](https://github.com/Shadibuchanan/hyde-align/tree/3ed7596b03147b12315dcbaf2b00f60c7eeccd75)，固定提交 `3ed7596b03147b12315dcbaf2b00f60c7eeccd75`，公开 QASPER dev 60 题（51 篇）及另一数据集的开发结果。作者对同一论文的段落池做 BM25 与 MiniLM 检索，另从 MiniLM 前 10 选择 BGE 重排或 Jev 片段；各保留五段。Jev 有外部模型成本，BGE 是对已有十段重排，不宜笼统描述成独立第二次全文检索。[方法与数据说明](https://github.com/Shadibuchanan/hyde-align/blob/3ed7596b03147b12315dcbaf2b00f60c7eeccd75/experiments/retrieval-comparison/README.md)。

| 所需信息 | 核查结果与限制 |
|---|---|
| 问题、文章及段落池 | [压缩池](https://github.com/Shadibuchanan/hyde-align/blob/3ed7596b03147b12315dcbaf2b00f60c7eeccd75/experiments/retrieval-comparison/pools.json.gz)可通过 GitHub 内容 API base64 取得，解压 SHA-256 `d31e3e5e6160b1af964b9faf24271260d160c34517b056adf66a5f843e325a2b` 与作者 summary 一致；压缩文件 SHA-256 `151412b575fa41a8ca1d474d52b54f20d65a2c5bc70e0b34420f3744b4c172b7`。QASPER 60 个唯一问题、51 文档，均可找到文档。文件含两数据集，本阶段仅分析 QASPER。 |
| 同题排序及证据 | [逐题表](https://github.com/Shadibuchanan/hyde-align/blob/3ed7596b03147b12315dcbaf2b00f60c7eeccd75/experiments/retrieval-comparison/per_question.jsonl)记录 BM25、dense、Jev 的前五段索引、召回与完整证据集合；[observations](https://github.com/Shadibuchanan/hyde-align/blob/3ed7596b03147b12315dcbaf2b00f60c7eeccd75/results/final/observations.jsonl)另记录 dense 前十、BGE 和 Jev 选择、标注证据集合。60 个题号两文件和段落池均唯一匹配；dense 前五及 Jev 选择一致，dense 前十索引均可映射段落池。完整定义为包含至少一整组标注证据，不是语义充分性认证。 |
| 首轮信号 | [decisions](https://github.com/Shadibuchanan/hyde-align/blob/3ed7596b03147b12315dcbaf2b00f60c7eeccd75/experiments/decision-pipeline/decisions.jsonl)与 60 题匹配，均有针对 dense 前十的 BGE 和 MiniLM 重排 logits；十个长度已核但排序／数值身份尚未完整重放。不能称原 dense 检索相似度已保存。BM25 分数可由原文和代码 CPU 重建，但本阶段未重算。 |
| 答案及引用 | observations 含 BGE 和 Jev 两种选择、两种 Qwen reader 的保存预测与参考；不含 BM25／dense 第一五段对应的成对答案。发布的引用目录 60/60 题可映射 BGE 和 Jev 所选段落且文本与段落池一致；只有 15/60 题覆盖第一五段、1/60 覆盖全部十段，这是引用目录范围，不影响已核的独立完整池映射。自动 F1／EM 不认证事实性或引文支持；空预测不能忽略。 |
| probe 与独立性 | 未发现本项目固定 probe 的同输入分数或隐藏状态；其他 Qwen 预测不等于固定 probe 特征。本项目训练材料与这 60 题的题目、论文及文本交叠尚未核查；该公开集合及其作者分析已暴露，不能当未见的盲测或未经核验的独立集。 |
| 权利、数据保存 | 仓库根目录未发现 LICENSE；QASPER 来源和池文件的具体许可、再分发及衍生用途尚待核实。临时 `/tmp/kba_*` 有公有源文件副本及含两数据集的池，仅用于本次检查、不在 Git、非备份；不将语料或原始文本提交。网页内容可能变化，固定提交／blob 和上述哈希用于定位，不认证内容语义。 |

观测文件实际 SHA-256 `673a0a5af2f04065aec2d7cb31cea71d6a3bd6cf4660a52de1e85b4fd2fd7ebb` 与作者清单一致。CPU 只读连接逐题计数，第一五段→BGE 完整证据：挽回 12、损失 3、均完整 20、均不完整 25；第一五段→Jev：13、0、23、24。对全题切换，仅说明可评差异，不是同 K 路由效果。未计算模型分数或 probe 性能。

## 其他候选及停点

此前 pouyapd/TrustRAG 的 Zenodo 记录仍不可直开；作者 [README](https://github.com/pouyapd/TrustRAG/blob/25971365456491020dc27baa2b75f8b11c243d2f/README.md)称另一标注归档含 200 个单位的上下文与标签，尚未实读，未知是否覆盖两臂。ADORE 固定提交 `288e9897af910f18934adb924034318406ea680e` 的 SciFact qrels 和两个排名文件存在；抽查 BM25 run 标签为 `adore_lastround` 且分数为 999、998 等，不能当原问题首轮真实 BM25 分数；BGE 同路径有实数但查询改写关系未证明。候选数据尚未完整映射原文，不优先。

## 决定与下一步

hyde-align 已具备同题输入、两种选择、部分检索信号与独立参考的**候选结构**，足以推进第二阶段：对第一五段→BGE 的局部重排拟订候选比较合同并核查可离线复现的 logits／标签；也可探索 BGE→Jev 的已有成对答案，但不以此替代首轮检索补检索。正式实验或 probe 前向仍不放行：先完成数据权利、旧数据重叠、实际提示适配和全题 probe 成本核查。作者报告其评测集已用于研究，当前分析同样已暴露；任何同批分析只能是探索性的。

未保存外部归档到 Git；第三方权利与临时目录持久备份未落实。历史模型、runs、来源快照及恢复边界见 [迁移说明](../server-migration.md)，本轮未重核；未读取 380 封存正文、未改原预算，软件版本主线与旧十题继续停止／暂停。
