# 2026-11-30：GPU 占用与下次执行交接

用户提供 10:22:46（Asia/Shanghai）的 `nvidia-smi`：唯一 GPU 0 为 RTX 3090，利用率 91%，温度 86°C，显存 5701/24576 MiB，其中 PID 448664 的 `.venv/bin/python` 约占 5686 MiB。该信息仅是当时快照，不代表当前设备状态；不终止未知进程。用户尚未执行三路线 GPU 命令；本次检查 `runs/answer-change-three-route-interface-v1` 不存在，IRS 真实输入复核接收目录亦不存在。

下次恢复项目背景时先检查 IRS 真实输入复核及 GPU 开发运行目录；若 GPU 运行仍未开始，明确提醒用户执行[六次调用开发包](../review/2026-11-30-three-route-interface-v1/README.md)。先由用户用 `nvidia-smi` 确认空闲、支持 bf16 且至少 18 GiB 显存可用；在项目根目录执行：

```sh
CUDA_VISIBLE_DEVICES=0 ANSWER_CHANGE_USER_EXECUTED=1 /large_disk/wf/miniconda3/envs/kba-rag/bin/python -m scripts.answer_change_three_route_dev collect
```

如选择其他物理设备只修改 `CUDA_VISIBLE_DEVICES`。结束或报错请用户提供终端输出，保留运行目录，不覆盖或重试已有目录；助手先核验记录及 seal，再进行知情逐项分析。如已存在部分或完整运行，先检查现场，不自动要求重跑。此包仅已暴露 IRS 一条规则的两题、同 7B 三路线共六次开发调用，非独立复核或未见规则验证。v2 未冻结、未来规则未选，旧十题暂停、380 正文封存，原门禁与预算不变。
