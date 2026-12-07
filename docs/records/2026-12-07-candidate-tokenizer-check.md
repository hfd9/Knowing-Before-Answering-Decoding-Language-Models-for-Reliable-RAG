# 2026-12-07：候选首轮 P0 输入长度检查

状态：review_complete；第四阶段后的 CPU 只读检查。用户要求持续按计划推进；仅加载本地 tokenizer，不加载模型权重、不产生 probe 状态、不生成答案。候选是第三方已暴露 QASPER dev 60 题，不改变原门禁预算。

用[第一阶段](2026-12-07-paired-candidate-phase1.md)身份已核的临时压缩段落池及 observations，按题号取原始问题及 dense 前五段，调用 `scripts/evidence_experiment.py` 的 `render_input(row, 'free', 'chat', tokenizer)` 与 `encode(..., 'chat')`，使用项目原 P0 / chat 渲染，不截断、不记录或提交题目文本。60 条输入 token 数最小 251、中位数 693.5、最大 1755；超过 4096 和 32768 的均为 0。tokenizer 报 `model_max_length=131072`，这只是配置值，不是实际模型、运行器或设备的可用上下文保证。仅检查首轮五段，未检查其他输入、语义、模型权重或GPU。

本机 `/large_disk/wf/miniconda3/envs/kba-rag/bin/python` 的 transformers 4.56.2、tokenizers 0.22.2；本地模型目录 `tokenizer.json` SHA-256 `c0382117ea329cdf097041132f6d735924b697924d6f6fc3945713e96ce87539`，`tokenizer_config.json` SHA-256 `5b5d4f65d0acd3b2d56a35b56d374a36cbc1c8fa5cf3b3febbbfabf22f359583`；仅哈希这两个文件，未验证全部 tokenizer 文件或与旧封存清单相同。模型和其他环境依赖一致性尚未核对。

命令依赖临时 `/tmp/kba_qasper_pool.b64` 与 `/tmp/kba_candidate_observations.jsonl`，它们不是备份；解压池及 observations 的指纹见[第三阶段](2026-12-07-paired-routing-phase3.md)。恢复时应核对指纹和第三方用途权限，以项目 Python 将 pool 的 `questions` 按 question_id 连接 observations 的 QASPER 记录，再把 `selected_ids.first5` 映射 `documents[question.document]` 中的文本，按上述两个函数计算 token。记录仅保留汇总，没有永久保存题目、逐题 token 或完整渲染；其可重复性依赖固定来源、同一 tokenizer 和代码。结果不认证 probe 在这种问题上有效。

旧训练数据与候选的实际题目／文章／文本重叠、模型分片与运行时一致性、资料许可和成本仍未核；用户此前冻结预算不变，不自动发起新前向。项目旧材料来自发布 train 的部分底题，但这不足以推断 QASPER 的无重叠。历史模型、probe 及 runs 备份和迁移边界见[迁移说明](../server-migration.md)；未读取 380 封存正文，旧十题暂停。
