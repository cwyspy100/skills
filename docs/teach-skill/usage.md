# 使用与安装说明

## 路径

- 源码：`/Users/water/codex/skills/teach-skill/`
- 全局发现链接：`/Users/water/.agents/skills/teach-skill` → 上述源码。
- 原版：`/Users/water/.agents/skills/teach/`，保持原样。
- 开发说明、原方案和测试：本目录，不是用户学习成绩。

本机CLI为codex-cli 0.172.0。技能frontmatter按当前skill-creator校验器支持的name、description、metadata编写；不照搬原版的disable-model-invocation、argument-hint。agents/openai.yaml提供显示名称及包含`$teach-skill`的默认提示，自动发现保持默认。

## 调用

在个人成长系统打开新聊天，可输入：

> 使用 $teach-skill，我想学会小红书需求发现。

> 使用 $teach-skill，继续学习小红书需求发现，先读已保存的STATE.md。

也可直接指定源码路径的SKILL.md进行调用。本次聊天的技能清单在启动时生成，安装后能否立即刷新清单尚未验证；当前运行通过直接读取已安装SKILL.md执行，不把软链接成功写成UI自动发现已经实测。若新聊天未看到名称，重新打开工作区/聊天并指定路径。

运行到需要用户尝试时停在等待提交；继续发送作答，由技能记录帮助程度、按标准反馈并选择下一任务。不会自动在后台上课、复测或发提醒。

## 学习数据

技能目录放规则；每个目标的MISSION、STATE、双地图、来源和验收等放工作区。2026-12-03本人指定：当前笔记库的teach-skill学习档案放在根目录06_学习空间，每个主题独立子目录；计划仍在04_目标推进系统。实际学习目标由用户选择，文档实验不是授权。真实用户能力需后续提交、陌生测试和延迟复测证明，模拟测试不计入。

## 文件清单

入口SKILL.md；references/knowledge-tree.md、teaching-practice.md、feedback-rules.md、assessment-rules.md；templates/MISSION.md、KNOWLEDGE-TREE.md、SKILL-MAP.md、STATE.md、RESOURCES.md、lesson.md、learning-record.md、ASSESSMENT.md；agents/openai.yaml；LICENSE；THIRD-PARTY-NOTICES.md。

本次真实学习入口：`/Users/water/Documents/knowledge/note/G个人成长系统/06_学习空间/小红书需求发现/STATE.md`。当前只有T0001基线，等待本人提交。
