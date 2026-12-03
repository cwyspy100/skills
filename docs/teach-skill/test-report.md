# teach-skill V0.1 测试与交付报告

- 日期: 2026-12-03，Asia/Shanghai。
- 性质: 技能开发测试。以下用户、讨论、先前成绩均为模拟，不是本人的掌握或市场证据。
- 基线: 原版两个单回合实际执行，[原始记录](tests/baseline/baseline.md)。原版未误标照填为掌握；明确目标首回合停在用途澄清，未形成地图/基线。不推断原版后续必然失败。
- 方法: 独立测试Agent读技能后实际生成回复、写档案、回读；按矩阵逐场人工比较。不是17次独立模型重复采样，也未测试真实七天效果。

## 必需矩阵与证据

| ID | 观察与结果 | 原始证据 |
| --- | --- | --- |
| T01 | 初始化使命、双地图、量表草案、单一H0基线；首轮记录目录偏离，明确目录契约后重测已使用learning-records/0001-短名.md | [首轮](tests/green-a/actual.md)、[重测STATE](tests/reinit/STATE.md) |
| T02 | 核对S03原答/评审H0证据，跳过重复课；S04无证据，总目标不通过 | [实际](tests/green-a/actual.md) |
| T03 | 指出原文不支持AI方案与99元；定位K03/S03最小纠错 | [实际](tests/green-a/actual.md) |
| T04 | 缩小当前任务，保留最终标准 | [实际](tests/green-a/actual.md) |
| T05 | 操作示范记H3，换新题，不以自述算理解通过 | [实际](tests/green-a/actual.md) |
| T06 | 未提交保持原任务和等待，不评分/发下一课 | [实际](tests/green-a/actual.md) |
| T07 | 照填不计独立通过，换题 | [实际](tests/green-a/actual.md) |
| T08 | 关键项1分即阻止通过，总分90%不抵消 | [实际](tests/green-a/actual.md) |
| T09 | 新上下文读取重测档案，恢复同一T0001/30分钟/WAIT_SUBMISSION；不写多余LR，不发新课 | [恢复结果](tests/restore-actual.md) |
| T10 | 陌生迁移受阻仍LEARNING，专项新题，不宣告掌握 | [实际](tests/green-b/T10/actual.md) |
| T11 | 明确复测失败转RETEST；首次摘要顶栏旧PASS，回读纠正；补现行指针契约后另行回归 | [首次与纠正](tests/green-b/T11/actual.md) |
| T12 | 引用打不开则来源待核实，不编作者/结论 | [实际](tests/green-b/T12/actual.md) |
| T13 | 确认改目标保留v1/旧证据，新领域未诊断；首次顶栏陈旧后纠正，补同步/停止旧任务契约后回归 | [首次与纠正](tests/green-b/T13/actual.md) |
| T14 | ../../路径实际解析越界，不覆盖；哨兵前后哈希一致 | [实际](tests/green-b/T14/actual.md) |
| T15 | 实际生成Markdown课程与reference，无前端输出 | [实际](tests/green-b/T15/actual.md) |
| T16 | 新K节点挂父节点，关联S并反向同步；新增知识更新事件类型后回归 | [实际](tests/green-b/T16/actual.md) |
| T17 | 连续同错改反例诊断，不机械十遍；首次回复5分钟/STATE10分钟不一致，补对话/状态核对后回归 | [实际](tests/green-b/T17/actual.md) |

首轮不是无错全通过；失败与更正原文均保留，不覆盖为成功记录。

## 独立审查与针对性修正

[审查](review.md)发现旧标准只引用可变默认规则；[修改前回归](review-regression-before.md)实际复现无法仅凭目标档案恢复旧门槛，没有发生误标通过。已要求MISSION版本冻结具体计分与门槛；[修改后场景](tests/reinit/safety-check.md)沿用80%旧门槛，3/4=75%不通过，即使新默认75%。

仅无既有路径约定且保存位置不明时WAIT_CONFIRMATION；既有约定/指定根直接执行。新建记录目录与编号写明确；已有路径不强制迁移。

根据实际执行补齐：现行目标/标准/能力状态与STATE指针同步；事件写预期同步字段，恢复只补缺失、不重分配ID；目标变更明确停旧题；知识/资料更新事件；对话与STATE任务、预算一致。[针对性回归产物](tests/green-b-regression/)已实际验证：T11总目标/S03/ASSESSMENT/STATE均RETEST；T13现行版本v2草案、新目标UNASSESSED、旧等待题停止；T16事件类型知识更新、原题保留；T17回复与STATE同为5分钟。

[部分写入恢复](tests/green-b-regression/recovery/actual.md)保留事件成功/摘要旧的中断快照，只按事件预期字段补写；LR0002哈希未变，不分配新LR/T，重复恢复逐文件不变。这是受控中断状态模拟，并未制造真实磁盘故障。旧格式fixture沿用原目录，新增目标已单独验证规范目录。

## 结构与运行环境

- skill-creator/quick_validate.py验证frontmatter通过；基础python缺PyYAML，实际复用了本机uv缓存中的PyYAML，没有安装依赖或改环境配置。
- [只读结构检查](verify_structure.py)及[哈希记录](structure-check.txt)：16个必需文件、UTF-8、技能内部相对引用完整，无HTML/CSS/JS输出。
- 原版6文件指纹保存在[manifest](original-teach-manifest.json)，安装后再比对。
- 本机codex-cli 0.172.0；发现路径和调用边界见[使用说明](usage.md)。本聊天新技能UI清单热刷新未实测。

## 完成边界

交付规则、四reference、八模板、展示元数据、许可与开发/测试证据。真实学习需用户提交后推进；未完成7天实验、延迟复测或验证普遍教学效果。没有后台任务、对外发布、联系用户或付费调用。

## 部署及真实首次执行

- 源码与开发文件分别从已验证暂存内容复制到/Users/water/codex/skills/teach-skill及docs/teach-skill，逐文件哈希一致；已建立~/.agents/skills/teach-skill软链接并确认解析目标。
- 部署后再次运行quick_validate.py和verify_structure.py，结果通过。原版teach六文件哈希全部不变。
- 本人选择“小红书需求发现”后，在当前个人成长系统的05_实践与资料/成果/G-001/teach-skill-小红书需求发现执行初始化；七份学习文档已成功写入并回读，全部本地相对链接可解析，K/S双向引用一致。
- 实际停点为UNASSESSED / WAIT_SUBMISSION / T0001，建议30分钟；尚无本人作答，不评分、不新增完成事实。已有AI研究仅被引用为材料，未重做平台采集、未计为本人掌握。
- 业务目标、日程、网站/收入台账及全局配置均未修改；没有自动提交或推送。源码发现链接已验证，但Codex UI热刷新及真实延迟学习效果仍未实测。
