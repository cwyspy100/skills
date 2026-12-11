# 可复算评分与证据门槛

权重、0–5 评分与 A/B/C/D 区间沿用原稿第 4、8 节。分数是研究者判断，不是统计市场测量。

网站字段与权重：small_scale 20、growth 20、checkout 20、product_focus 20、data_confidence 20。机会字段：pain 25、frequency 20、willingness_to_pay 25、competitive_gap 15、build_distribution 15。

每项输入 score（0–5 或 null）、rationale、sources（直接 HTTP(S) 证据链接数组）。明确缺证据用 null，不是 0。0 表示已知不适配/没有该信号，必须同样附依据。所有维度都有证据才计算总分与档位；缺项只报告已知分数贡献和证据覆盖权重，不重新缩放。

建议锚点，允许 1–4 中间分但必须解释：

|维度|0|3|5|
|---|---|---|---|
|small_scale|已证实为大规模成熟平台|可能适配但规模判断有限|多证据显示聚焦的小规模产品，排名仅辅助|
|growth|已知没有正增长|正推介增长但基数/绝对规模不完整|正增长与足够基数、多个观察互相支持|
|checkout|来源明确与产品支付无关|可信推介列表＋官网公开收费|直接公开 Stripe Checkout 证据；仍不证明成功支付|
|product_focus|无法识别产品任务|用户和任务清楚但范围较宽|特定人群、单一任务和输入输出清楚|
|data_confidence|数据无法解释|时期和来源清楚但字段有缺失|范围、字段、覆盖与独立核查充分|
|pain|用户证据表明无实际影响|反复工作受阻或明显时间损失|严重、可量化损失且有独立用户证据|
|frequency|已知是孤立非重复情形|至少多个独立观察，注明实际数量|多来源、多用户一致重复|
|willingness_to_pay|明确拒绝付费且无替代支出|有具体预算/采购或现有支出线索|与该问题对应的已付款、预付或付费试点|
|competitive_gap|替代方案充分解决|有具体且有证据的局限|目标人群关键流程被多个替代方案共同遗漏|
|build_distribution|依赖/成本/获客明显不可承受|可实现但有关键未知|窄范围可做，经济性及首批用户渠道有依据|

没有用户证据时 pain/frequency/willingness_to_pay 留 null；仅官网报价不能证明付费意愿。willingness_to_pay>=4 必须附 payment_evidence，说明具体付费行为或承诺与问题的关系；代码检查字段存在，Codex 必须核对真实性。

临时 assessments.json：

```json
{"example.com":{"website":{"product_focus":{"score":4,"rationale":"面向明确用户的一项任务，来源支持该判断","sources":["https://example.com"]}},"opportunity":{}}}
```

只填已核实的项。满项按 `sum(score/5*weight)` 计算，80/65/50 为参考分界。不完整评分不能与完整分数按高低混排。最终建议按痛点和证据解释；不让评分替用户做市场决定。
