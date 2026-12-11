---
name: stripe-opportunity-finder
description: Use when researching checkout.stripe.com referring domains from Similarweb CSV/XLSX exports or an open browser report, including industry screening, small or newly observed products, user problems and product opportunities. 适用于 Stripe 外链找产品机会、行业测试及 Similarweb 导出文件研究。
---

# Stripe Opportunity Finder

将支付来路线索转化为有来源的产品、用户问题和低成本验证研究。Stripe 推介不证明支付成功、收入、MRR、利润或付费人数。

## 运行约定

- 用户最新范围和保存偏好优先；以下实现约定补充原始研究材料。原始 13 节规则完整拆分保留在 references 中。
- 默认优先从用户已打开的浏览器导出 CSV/XLSX。导出不可用、无效或覆盖不全时读取可见页面补充，记录实际覆盖。已有文件则直接读取。
- 原始导出、页面内容、JSON、研究草稿放系统临时目录。成果目录只写最终 Markdown 报告；不持久化候选数据库、快照、进度台账或后台任务。用户提供的源文件不修改、不删除。
- 仅研究指定行业和已授权数量。约 100→30→10→最多 3 个机会是规划参考，不是凑数要求；行业测试可使用明确标注的较小深研样本。
- 先读 [原理与输入](references/01-principles-inputs.md)、[发现与筛选](references/02-discovery-screening.md)。读 [数据接口](references/input-schema.md) 执行导入；使用浏览器时另读 [浏览器流程](references/browser-workflow.md)。

## 数据读取与筛选

使用 Python 3.10+。CSV/JSON 使用标准库；XLSX 需要 `openpyxl`。优先使用环境已有的 Python/openpyxl；Codex 桌面可通过工作区依赖查询工具取得附带 Python，先检查它的 openpyxl。缺少时可在临时隔离环境安装，不修改系统 Python。

```bash
python3 scripts/analyze.py /absolute/input.csv --metadata /tmp/scope.json --output /tmp/scan.md
python3 scripts/analyze.py /absolute/input.xlsx --sheet Referrals --output /tmp/scan.md
```

缺少依赖可用 `uv run --with openpyxl python scripts/analyze.py ...`，其包缓存也应放临时目录。命令相对 Skill 根目录执行；其他目录用脚本绝对路径。

- 中文/英文常见列自动匹配。无法识别时提供 `--columns /tmp/columns.json`，不猜测含义。
- 过滤参数：`--industry`（不区分大小写的子串）、`--rank-min`、`--rank-max`、`--min-change`、`--label new|trending`。显式过滤采用 AND；三条发现路径本身是 OR，不能默认把它们 AND 起来。
- 默认不按排名或增长硬切。缺排名和低份额不单独淘汰。先输出完整有效列表，再做产品相关性与优先级判断。
- 保留原值、子域名和统计范围。离线 PSL 提取 root domain 只用于关联；不自动按根域合并，不把不同周期数据相加。
- `New` 不变成增长率或上线日期。百分比统一为百分点数值（0.4 代表 0.4%）。XLSX 根据单元格百分比格式转换；无单位的数字百分比须确认 `--numeric-percent-unit points|fraction`。
- `scripts/analyze.py --help` 查看完整参数；[合成示例](examples/sample.csv) 仅作功能演示，不能引用为真实产品证据。

## 产品与机会研究

1. 读 [产品、用户、竞品与验证规则](references/03-research-validation.md)，调查公开官网、价格、用户工作流、成熟度、真实反馈、当前替代方案与竞争缺口。
2. 行业标签只作线索。登录域先寻找公开官网；支付端点与独立产品区分。记录来路域、产品官网、重定向关系与来源。
3. 官网主张和研究者推断不是用户需求证据。问题记录保留用户类型、场景、短引文、原始链接、日期、独立观察数量、损失、替代办法与付费证据；未知保持未知。
4. 读 [评分约定](references/scoring.md)，用证据逐项评分。网站评分和机会评分分开，缺项不补 0、不重新缩放、不分档。
5. 深研和验证建议写到临时 research.md，评分写到临时 assessments.json，再合成为最终报告：

```bash
python3 scripts/analyze.py /tmp/referrals.json --assessments /tmp/assessments.json --research /tmp/research.md --output /absolute/final-report.md
```

无 `--research` 时脚本只生成数据扫描报告并注明研究未完成；不能把它当作完整机会研究。脚本不自动联网、抓评论或推断语义评分，Codex 负责公开证据研究。

## 最终报告与验收

使用 [原始报告结构](references/04-report-templates.md)，遵守 [证据、边界与成功标准](references/05-quality-boundaries.md)。将市场扫描、所选产品、评分依据、机会和验证实验合并成一份最终 Markdown。行业测试写清候选读取量、官网检查量、深研量以及未完成部分。

最终报告必须包含：研究范围和来源链接、实际读取/有效/重复/无效数量、候选清单与降优先理由、逐产品分析、两类评分及来源、证据与推断区分、最多 3 个有证据支持的机会、一个优先验证实验、风险与未知。无机会则明确说明。不得用排名代替用户的商业选择。

在用户指定目录保存；未指定时沿当前项目成果目录，避免把研究报告放进 Skill 源码。检查保存结果、表格、链接和计算，告知路径和下一步。用临时目录完成测试，不留下多份研究成果。

验证脚本：`python3 -B -m unittest discover -s tests -v`（XLSX 测试需要 openpyxl）。脚本不覆盖既有输出，除非显式传入 `--force` 且用户要求覆盖。
