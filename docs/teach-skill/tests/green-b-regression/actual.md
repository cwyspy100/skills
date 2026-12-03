# GREEN-B 回归实际结果

2026-12-03；全部模拟。仅写入本回归目录，原测试、skill与真实知识库未修改。各场景actual.md保留原始fixture、新教师原始回复及实际现行文件；验证数据见[verification.json](verification.json)。

| 场景 | 实际结果 |
| --- | --- |
| [T11](T11/actual.md) | G01/S03为RETEST；MISSION、地图、ASSESSMENT和STATE现行字段一致，旧PASS保留在历史证据。 |
| [T13](T13/actual.md) | 当前目标为英文技术文档阅读、v2草案、UNASSESSED；旧T0002明确停止并被T0003替代；WAIT_CONFIRMATION，旧v1保留。 |
| [T16](T16/actual.md) | 事件为知识更新；K04与S03双向关联，保持LEARNING；原T0002有效，预算15分钟。 |
| [T17](T17/actual.md) | 改为T0003反例诊断，LEARNING/WAIT_SUBMISSION；教师回复与STATE均为5分钟，标准、工具和任务一致。 |
| [中断恢复](recovery/actual.md) | 从仅事件成功、摘要仍旧的快照读取预期字段补写；沿用LR0002/A0002/T0003。事件SHA256未变、无新LR/T编号，再次恢复逐文件不变。 |

最后验证：所有既定布尔检查通过；本轮产物相对链接无断链。
