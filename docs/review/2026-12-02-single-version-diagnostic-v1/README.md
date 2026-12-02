# 已暴露 IRS 四格：单版本短问开发诊断

状态：四次真实运行已完成并核验，详见[结果记录](../../records/2026-12-02-single-version-diagnostic-results.md)；不要覆盖重跑。选择理由、旧输出四行表、作者参照、评分及继续／停止判据已写入[预先协议](protocol.md)，并纳入运行清单哈希。四次调用针对同一已暴露规则的两个金额、两个年份；只给对应年份的一个原摘录和作者日期元数据，分别询问是否严格超过及此项限制是否排除。独立法律和引用语义复核尚不存在，结果只用于知情开发。

此诊断相对先前三路线输出同时改变了版本数量、日期是否明确和问题形式，不能作为单变量因果对照；也不是 unknown 示例的单变量检验。同一 Qwen2.5-7B，独立会话、贪心、单 beam、最多 768 新 token；真实 tokenizer 四题各 269 输入 token。模型文件哈希、依赖和计划复核通过；16 项相关 CPU 测试通过（含四条模拟生成、EOS／seal、截断及拒绝覆盖）。模拟不是实际 GPU 推理。

## 历史执行说明（已完成）

先用 `nvidia-smi` 检查 GPU 空闲，确认支持 bf16 且至少 18 GiB 可用显存；助手当前会话无法与 NVIDIA 驱动通信，不能替代用户侧检查。项目根目录执行：

```sh
CUDA_VISIBLE_DEVICES=0 ANSWER_CHANGE_USER_EXECUTED=1 /large_disk/wf/miniconda3/envs/kba-rag/bin/python -m scripts.answer_change_single_version_diagnostic collect
```

换物理 GPU 只修改设备编号；程序先重算模型哈希、检查依赖，可能需数分钟。完成或报错后保留整个 `runs/answer-change-single-version-diagnostic-v1/`，把终端输出交给助手；不要删除、覆盖或重跑已有目录。助手先用同一 Python 执行 `-m scripts.answer_change_single_version_diagnostic verify` 核验，再按冻结协议逐题报告比较、窄结论、引用及错误，不自动把程序或模型结果当法律结论。截断或异常停止并保留未封存部分现场。

本包不授权多规则采集；v2 未冻结、未来规则未选、真实检索后置，旧十题暂停、380 题正文封存及原门禁预算不变。
