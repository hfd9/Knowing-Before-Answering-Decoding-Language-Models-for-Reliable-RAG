# 2026-12-07：公开逐题双方法证据定位候选

状态：review_complete；操作者：助手；范围为公开结果文件的事后可行性检查，未执行模型、GPU 或新检索。用户要求持续推进并记录。检索词包括 QASPER retrieval outputs、precomputed retrieval runs 与 BEIR qrels；这是定向搜索，不是系统综述。

## 发现及核查

发现与 Zhao 同名但不同作者的 [pouyapd/TrustRAG](https://github.com/pouyapd/TrustRAG/tree/25971365456491020dc27baa2b75f8b11c243d2f)，作者自述为未同行评审的投稿研究；固定标签 v1.1.0 解析为提交 `25971365456491020dc27baa2b75f8b11c243d2f`。其 [说明](https://github.com/pouyapd/TrustRAG/blob/25971365456491020dc27baa2b75f8b11c243d2f/results/localisation/README.md)在 QASPER dev 对可定位参考证据的 290 题、111 篇论文，比较同一 gold 文章内部 BM25、BGE 等排序，256 token、32 overlap。只要片段与任一标注证据重叠至少一个字符即视作命中；因此并非完整证据、最终回答有据或正确的认证，也假设已经知道正确文章。

通过 GitHub 只读接口实际读取 [localisers_qasper.json](https://github.com/pouyapd/TrustRAG/blob/25971365456491020dc27baa2b75f8b11c243d2f/results/localisation/localisers_qasper.json)，Git blob SHA-1 `5dd470c09d0c0d66582e3c9568b99f4f8df45a1d`；以及 [within_document_qasper.json](https://github.com/pouyapd/TrustRAG/blob/25971365456491020dc27baa2b75f8b11c243d2f/results/localisation/within_document_qasper.json)，blob `420a0ba9a76be320e9f99d15a74868e7e9399379`。前者的 BM25 和 BGE 各 290 行，含 question_id、doc_id、文档块数、金证据块数、首个金块排名及 hit@1/3/5；未包含完整检索片段 ID／文本、首轮模型分数或项目 probe 分数。后者另含其他模型和全库按题 A/C 字段，但同样检查到的行字段不含完整结果列表。仅据两个实际读取文件表述，不排除该项目别处或外部归档包含更多材料。

将前者 BM25、BGE 按 question_id 连接：两侧各 290 唯一 ID、无缺失、doc_id 全一致。下表事后由已有布尔命中字段独立逐行计数，挽回指 BM25 未命中且 BGE 命中，损失反之；不涉及策略选择：

| 每题保留片段数 | 挽回 | 损失 | 两者均命中 | 两者均未命中 |
|---:|---:|---:|---:|---:|
| 1 | 62 | 30 | 54 | 144 |
| 3 | 56 | 24 | 144 | 66 |
| 5 | 43 | 17 | 202 | 28 |

前 1 的 30／62 与该项目配对表一致；上表是全部切换的结果分布，不是只切 K 题的收益，也不是本项目 probe 结果。逐题 gold 命中和首个 gold 排名只能用于事后评价，不可作为运行时选题特征。无 probe 分数，无法选择 K、评价真实路由或算其额外贡献。

复算方法：读取上述 JSON 的 `rows.bm25` 与 `rows.bge`，各按 question_id 去重并校验双侧及 doc_id，逐字段 `hit@1`、`hit@3`、`hit@5` 交叉计数。计数在工具内存中完成，未下载持久源文件；Git blob 身份由 GitHub 返回，未本地计算 SHA-256，也未核验源语义或原实验执行。未来复核须固定提交重新获取文件并自行核 blob、权限与数据定义。

进一步只读查看固定提交的完整递归文件树，接口标记 `truncated=false`；按 `score`、`ranking`、`annotation`、`cache`、`chunk` 筛文件名，未发现显然的完整排名／分数缓存。这只是文件名筛查，不能证明其他命名的文件无所需数据。[仓库 README](https://github.com/pouyapd/TrustRAG/blob/25971365456491020dc27baa2b75f8b11c243d2f/README.md)还提及独立的人工标注归档；尝试打开 Zenodo 记录 22879569 时网页工具返回不可访问，未检查其内容，可能含部分检索上下文，不应先行排除或视作包含完整 290 题两臂。

同轮还核查 [ADORE](https://github.com/aminbigdeli/ADORE) Git 文件树：存在 BEIR SciFact/FiQA 多组 TREC 排名与 qrels，可能支持检索级配对；README 描述的 ADORE 使用 LLM 改写，不能未经核查当原始查询首轮基线，TREC ID 还需映射语料，答案及 probe 不随之保证。未读取／分析其题目。Zhao 的工程仓库文件树确认其 10 题试点有 keep、hybrid 和检索审计；抽查首行含片段 ID 而非片段正文，README 称 PDF／索引未打包，不能当其 188 题 QASPER 留出。

## 去留与下一步

这是可复用的**结果层双方法候选**，可用于探索结构性挽回／损失的可用规模，不能直接检验冻结 probe、输入分数基线或答案收益。后续优先只读检查该项目是否公开同一批完整检索排名、分数和可恢复片段映射；若不能找到，应明确需原始数据、环境和新模型计算，不能假装现有逐题标签足够。另可核查 ADORE 运行文件的查询来源及语料映射，先不选正式实验数据、不训练、不调用模型。独立性指新数据与本项目已暴露材料的关系尚未核验，QASPER 原数据和其他来源具体用途／再分发权利未审定。

本记录与交接由 Git 管理；第三方源文件和语料未持久下载，仓库软件 MIT 许可不自动解决数据权利，网络源后续可能变化。现有 runs／模型和备份边界仍见 [迁移说明](../server-migration.md)，本轮未重新盘点或读取封存正文；旧十题暂停、380 封存、原预算不变，软件版本主线不重启。
