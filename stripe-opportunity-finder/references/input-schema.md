# 输入接口与数据约定

`scripts/analyze.py` 支持 CSV、TSV、XLSX、JSON。至少需要 domain 列。CSV 自动尝试 UTF-8 BOM、UTF-16、GB18030 和逗号/分号/Tab；前 50 行查表头。XLS 不支持，须由用户提供 XLSX/CSV，不修改原文件。

常见映射：Domain/Referring Domain/域/域名→domain；Industry/Category/行业→industry；Global Rank/全球排名→global_rank；Traffic Share/流量份额→traffic_share；Change/变动→change；New/新发现→discovery_status；Trending→trending_status。其他字段与原稿第 2 节一致。

不识别的导出列通过 `--columns` 提供 JSON：`{"Referrer Site":"domain","Share of Traffic":"traffic_share"}`。映射不确定先确认语义。多个列映射同一字段会报错。

XLSX 读取类型及百分比格式，使用公式缓存，不执行宏/公式。默认只在存在唯一含 domain 表头的工作表时选择；多个候选表必须显式 `--sheet`。公式无缓存即缺失。依赖 openpyxl；可用运行环境已有版本，或临时隔离环境安装 `openpyxl>=3.1,<4`。

百分比内部使用百分点：`0.4%`→0.4；Excel 格式化 `.004`→0.4。无百分号的数字含义可能不明，默认按百分点保留并加警告；核实后用 `--numeric-percent-unit points|fraction`。百分比有逗号且没有小数点（如 `0,4%`）存在地区格式歧义，保留原值、标 unparsed 并要求先确认转换，不默默放大。正负号/↑↓保留；New/新→change=null、discovery_status=true。缺失值为 null，不当成 0，未知标签也保持 null。排名须为正整数。`<0.01%` 保留为边界信息，不当作精确 0.01%。

上下文通过 `--metadata /tmp/scope.json` 补充：entry_domain、date_range、geography、traffic_type、include_subdomains、industry_filter、source、collected_at、displayed_total、numeric_percent_unit。可加 executive_summary 在报告前显示已完成的研究结论。JSON 输入也可直接含 metadata + records。逐行明确值优先于全表默认上下文。

规范化：保留完整 host（含 www/app 等）、原值与多来源观察。拒绝空格、无点域名、IP、非 HTTP(S) URL 和带用户名密码 URL。root_domain 由附带离线 PSL 快照求得，包含 private suffix。它不说明产品身份，不触发自动合并。

去重键为 host＋date_range＋geography＋traffic_type＋industry_filter＋include_subdomains。相同范围多来源观察保留；冲突字段置空并标 conflict，不能静默选最后一条。最终报告以 S1/S2 对应逐行范围与来源；重复冲突原值直接并入最终 Markdown。按域名输入的评分不能跨多个统计范围混用，须先分为独立研究运行。行业筛选默认只匹配记录实际 industry，不把 industry_filter 假装成每站行业。

显式 --rank-min/--rank-max/--min-change 会排除对应字段未知的记录，并应在最终报告说明影响；默认探索不硬切。脚本无网络请求，只写指定 Markdown。不自动写标准化 CSV、JSON、台账或抓取文件。

## 离线 PSL 来源

assets/public_suffix_list.dat.gz 是当前 Codex bundled Tcl cookiejar 附带的 Public Suffix List 快照，保留原始 MPL-2.0 版权头。分发来源为本机运行时，采集于 2026-12-07，快照上游具体发布日期未知。上游为 https://publicsuffix.org/list/public_suffix_list.dat；新后缀可能滞后，应以已知限制注明，必要时从上游更新后重新测试。脚本不会联网更新。
