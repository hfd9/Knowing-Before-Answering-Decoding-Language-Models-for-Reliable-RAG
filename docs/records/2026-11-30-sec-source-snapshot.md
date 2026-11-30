# 2026-11-30：SEC 开发来源本地快照核查

时区 Asia/Shanghai；操作者助手。真实 IRS 输入复核接收目录不存在。

上次暂存的 IRS 快照记录先提交并推送；本次检查 SEC 已暴露材料。SEC 站点的 2021 年 PDF 直接下载返回 HTTP 403；改用 [2016 联邦公报 HTML](https://www.govinfo.gov/content/pkg/FR-2016-06-20/html/2016-14450.htm) 和 [2021 联邦公报 HTML](https://www.govinfo.gov/content/pkg/FR-2021-06-23/html/2021-13192.htm)。2021 HTML 是同一订单的另一呈现，不是原 SEC PDF 的相同字节。未保存响应头或最终跳转地址，哈希不证明来源真实性。

两份文件及 manifest 在 Git 忽略的 `runs/answer-change-sec-source-snapshot-v1/`，不会随推送迁移；manifest 接收时间为 2026-11-30 09:54:01（Asia/Shanghai）。2016 HTML 共 8999 字节，SHA-256 `f199943b4cf546dbe6458acbad992138cc435497bac6f51cd66171f5877490a9`；2021 HTML 共 10071 字节，SHA-256 `bf6d11f32ab8d6bb904206d85ecbc7543dde28e20dc39ba45105a0c4e880ab19`。manifest SHA-256 `c3288d4927ea2af3b9b7088f77cedaebd711ddbb40ca299fbe9c2852b7d36f88`。

通过 HTML 文本节点拼接和空白规范化，两版短摘录及紧邻的 qualified client 主体各出现一次；2021 文本生效日期短句出现一次。模型实际短摘录不含该主体，不能把补查的前文当成模型实际输入；也不能据此归因模型错误。运行 `python3 scripts/answer_change_sec_snapshot_verify.py` 重放文件哈希及上述匹配；这不是原始 HTML 字节连续匹配、独立法律复核或完整适用范围核验。

未新采样、评分、调用模型或使用 GPU，未访问 380 正文。v2 未冻结、未来规则未选、原门禁预算不变；真实检索后置。后续先查真实输入复核，有则先封存再关联；若无，保留现有知情开发结论并继续评分边界和来源核查。
