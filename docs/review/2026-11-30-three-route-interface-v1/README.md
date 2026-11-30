# 已暴露 IRS 两题：三路线 7B 接口开发检查

状态：已准备，真实 GPU 运行尚未开始。沿用已查看过输出的 IRS 一条规则、同答／异答各一条缺日期题，三路线共 **6 次独立首轮**。这是知情作者开发，不是独立复核、未见规则留出、方法效果估计或真实检索。IRS 年份来自作者元数据，独立法律和引用语义复核仍无。此包不改变原确认门禁或预算。

三路线同一 Qwen2.5-7B-Instruct，公共问题、事实、摘录、作者日期元数据、两个可选日期及 yes/no 结论代码相同；路线分别为直接回答、逐版自决、逐版 JSON 加程序合并。已知结论代码不是逐题参照；材料、提示及见过的错误均已暴露，无法声称消除开发偏差。结构化输出只检查 JSON、预定义代码、声明的引用 ID 和两个离散日期；日期之间不推断版本覆盖，证据 ID 不证明语义支持。遇到 unknown 或 conflict，不输出共同结论。解析结果是程序决策，尚未实现最终自然语言渲染，也不能自动认证正确性。

采用单条串行、贪心、单 beam、最大 768 新 token；真实 tokenizer 输入 438–499 token，上下文 32768。计划及清单固定在同目录，代码、材料、模型文件和依赖均有哈希或版本核验；运行先重算模型哈希，可能等待数分钟。43 项相关 CPU 测试通过，包括模拟完整和截断、封存改动检测、已有目录拒绝覆盖；模拟运行不是 GPU 推理。

## 用户执行

先运行 `nvidia-smi` 查看空闲 GPU。以下选择物理 GPU 0；若使用其他设备，仅修改 `CUDA_VISIBLE_DEVICES` 的编号。程序要求单个可见 CUDA 设备、支持 bf16 和至少 18 GiB 空闲显存，不保证设备独占。请在项目根目录执行：

```sh
CUDA_VISIBLE_DEVICES=0 ANSWER_CHANGE_USER_EXECUTED=1 /large_disk/wf/miniconda3/envs/kba-rag/bin/python -m scripts.answer_change_three_route_dev collect
```

预计约 5–20 分钟，仅为经验估计；文件重哈希、模型加载与生成速度会影响时间。正常完成时显示 `Run sealed; ask assistant to verify before interpretation.`。结束或报错后把终端输出交给助手；请勿删除或覆盖 `runs/answer-change-three-route-interface-v1`，也不要重复运行已有目录。空输出、截断或异常会停止并保留现场；助手会先核对原始 token、EOS、清单和 seal，再分开报告格式、逐版结论、条件合并及引文语义的知情判断。此包不执行追问续轮。
