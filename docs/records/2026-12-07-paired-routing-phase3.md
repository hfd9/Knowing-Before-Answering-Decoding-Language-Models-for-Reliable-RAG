# 2026-12-07：局部重排同预算 CPU 重放（第三阶段）

状态：review_complete。计算前提交的[探索口径](../review/2026-12-07-paired-routing-exploration-plan.md)固定 K、信号及分母；数据与全切换结果先前已暴露，非独立确认。使用[只读重放脚本](../review/2026-12-07-paired-routing-replay.py)，不加载模型、不访问网络或重跑检索。

60 题／51 篇论文：首轮 dense 前五完整覆盖任一标注支持集合为 23；所有题切换到同十段 BGE 重排前五后为 32（挽回 12、损失 3）。按首五段 BGE 平均 logit 从低到高选择，ID 升序破平局，结果如下；随机为无放回均匀选 K 的**精确期望**：

| 切换预算 K | 分数排序挽回 | 损失 | 净变化 | 切换后完整题数 | 随机期望挽回／损失／净变化 |
|---:|---:|---:|---:|---:|---:|
| 10 | 3 | 0 | +3 | 26 | 2／0.5／+1.5 |
| 20 | 6 | 0 | +6 | 29 | 4／1／+3 |
| 30 | 8 | 1 | +7 | 30 | 6／1.5／+4.5 |

这是这组已暴露数据上的事后诊断，不是冻结 probe、独立验证、真实补检索或回答准确率；题目共享文章，未作显著性结论。此信号在选择之前已经用 BGE 对**所有题的全部十段**打分，因此必须计入这笔成本，不能说只为 K 题付重排代价；未获取独立实测耗时／能耗。它也不是 MiniLM 原始分数，不等于 Zhao 多特征基线。完整标注集合覆盖是代理指标，不能保证语义支持。K=10/20/30 事先写定，但数据、作者的分析及全切换指标已暴露。

## 验证及恢复

作者 [pipeline.py](https://github.com/Shadibuchanan/hyde-align/blob/3ed7596b03147b12315dcbaf2b00f60c7eeccd75/experiments/decision-pipeline/pipeline.py) 的 logits 排序为分数降序、原候选位置破平局，选中后恢复原候选顺序。本脚本核验解压池及三个逐题文件 SHA-256、四来源 60 个唯一且一致的 ID、非空且存在的证据组、十段唯一、有限 logits、首五与作者保存一致、按规则重排的 BGE 选择逐题一致，并重算首轮标签与作者逐题表一致。另用独立短程序重新计数三个 K，得到 3/0、6/0、8/1；检查仅覆盖上述文件及算术，不认证原模型执行、标注语义、样本独立性或第三方来源真实性。

临时输入包括 `/tmp/kba_qasper_pool.b64`（公有压缩池的 base64）及 `/tmp/kba_candidate_{per_question,observations,decisions}.jsonl`；此前 GitHub 内容接口取得的原始字节与哈希见脚本常量，pool 的解压哈希与作者 summary 一致。临时目录可被清理，**不是备份**；Git 不包含原语料。取得同固定提交的四份文件并确认权利后将压缩池转成 base64、放置三个逐题 JSONL，使用：

```sh
python3 -B docs/review/2026-12-07-paired-routing-replay.py \
  --pool-base64 /tmp/kba_qasper_pool.b64 \
  --per-question /tmp/kba_candidate_per_question.jsonl \
  --observations /tmp/kba_candidate_observations.jsonl \
  --decisions /tmp/kba_candidate_decisions.jsonl
```

第三方仓库根未发现 LICENSE，数据与源码的具体使用和再分发边界、项目旧材料重叠尚未确认；未持久公开原文或源文件，历史模型与 runs 的备份及恢复见[迁移说明](../server-migration.md)，本轮未重新盘点。当前不能做 probe 同预算比较：同输入 probe 分数不存在；答案只保存 BGE/Jev 成对，不可挪用为本次 dense/BGE 的结果。下一步只读核查材料重叠、模型与运行适配、可授权的数据用途和成本估计，先形成可审阅条件；不自动模型/GPU、训练、扩题或读取 380 正文。原预算不变，旧十题暂停。
