# 已暴露 IRS 两题：结构化提示修订开发检查

状态：两次真实运行已完成并核验，结果见[记录](../../records/2026-12-02-structured-v2-dev-results.md)；不要重跑已有目录。旧六条已暴露输出促成的事后开发：同一 7B、两道已见 IRS 缺日期题，仅结构化路线共两次独立首轮。公共材料、代码及版本元数据与旧包一致，提示增加顶层对象示意；输入两条均 538 token，生成贪心、单 beam、上限 768。此包不比较新旧方法效果，不是独立规则留出或法律复核。提示样例是格式示意，不保证模型正确遵循；解析通过也不证明结论或引用语义正确。合成渲染草案不接入本包，程序只解析和合并、不输出最终自然语言回复。

清单及计划已固定；模型文件完整哈希、依赖、实际 tokenizer 和计划检查通过。运行沿用旧包的 GPU 守卫、持久记录和 seal，但使用独立目录。模型、版本、提示、计划任一不匹配会停止；遇异常保留现场。旧六条目录不更改。

## 历史执行说明（已完成）

先用 `nvidia-smi` 确认 GPU 实际空闲、支持 bf16、至少 18 GiB 空闲显存；在项目根目录执行（如换物理 GPU，只改设备编号）：

```sh
CUDA_VISIBLE_DEVICES=0 ANSWER_CHANGE_USER_EXECUTED=1 /large_disk/wf/miniconda3/envs/kba-rag/bin/python -m scripts.answer_change_structured_v2_dev collect
```

运行前程序重算模型哈希，耗时可能数分钟；生成本身视设备负载而定。正常结束显示 `Run sealed; ask assistant to verify before interpretation.`。结束或报错后提供终端输出，不删除或覆盖 `runs/answer-change-structured-v2-interface-dev/`、不重试已有目录。助手先用 `python -m scripts.answer_change_structured_v2_dev verify`（实际使用上面的 Conda Python）核验，再分别报告格式、逐版结果和语义限制；完整 seal、部分 attempt 和错误现场均保留。

真实 IRS 复核仍不存在；v2 比较协议未冻结，未来规则未选，原门禁预算不变。
