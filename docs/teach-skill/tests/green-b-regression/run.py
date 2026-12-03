from pathlib import Path
import json,re,hashlib

R=Path('/private/tmp/teach-skill-build/docs/teach-skill/tests/green-b-regression').resolve()
OLD=R.parent/'green-b'
DATE='2026-12-03'

def put(p,s):
 p=Path(p); assert p.resolve().is_relative_to(R)
 if p.exists(): p.read_text()
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s.rstrip()+'\n');assert p.read_text()==s.rstrip()+'\n'

def add(p,s):put(p,p.read_text()+'\n'+s)

def replace(p,a,b):
 s=p.read_text(); assert a in s,(p,a);put(p,s.replace(a,b,1))

def original(case,out=None):
 s=(OLD/case/'actual.md').read_text();raw=s.split('## 初始fixture\n```json\n',1)[1].split('\n```',1)[0]; fixture=json.loads(raw)
 d=R/(out or case)/'goal'
 for f,text in fixture.items():put(d/f,text)
 return d,fixture

def snapshot(d):return {str(p.relative_to(d)):p.read_text() for p in sorted(d.rglob('*.md'))}

def event(d,etype,raw,expected,review,hint='未发生',life='T0002已提交；T0003当前有效'):
 put(d/'records/LR0002.md',f'''# LR0002
- 日期: {DATE}
- 记录性质: 模拟
- 事件类型: {etype}
- 目标/任务ID: G01/T0002；下一任务见预期同步
- 标准版本: {expected['standard']}
- 关联S/K: {expected['nodes']}
- 任务生命周期: {life}
- 用户提交原文: {raw}
- 提示等级: {hint}；实际用时: 未知
## 本事件预期同步（恢复时复用编号，不另建事件）
```json
{json.dumps(expected,ensure_ascii=False,indent=2)}
```
## 评审与唯一下一任务
{review}
''')

def expected(status,task,action,criteria,budget,wait='WAIT_SUBMISSION',standard='v1已确认',skill='S03',nodes='K03/S03',aid='A0002'):
 return {'event':'LR0002','assessment':aid,'goal':'需求发现','standard':standard,'goal_status':status,'skill_states':{skill:status},'nodes':nodes,'STATE':{'task':task,'action':action,'criteria_tools':criteria,'budget':budget,'wait':wait,'phase':'PRACTICE','lifecycle':'当前有效'},'ASSESSMENT_event':{'conclusion':status,'source':'records/LR0002.md'}}

def sync(d,e):
 # Event-first recovery: all current fields and ID choices come from the saved event.
 def current_line(p,key,value):
  txt=p.read_text();prefix='- '+key+':'
  lines=txt.splitlines();idx=next((i for i,x in enumerate(lines) if x.startswith(prefix)),None)
  if idx is None: lines.insert(1,prefix+' '+value)
  else: lines[idx]=prefix+' '+value
  put(p,'\n'.join(lines))
 current_line(d/'MISSION.md','当前目标',e['goal'])
 current_line(d/'MISSION.md','当前标准版本',e['standard'])
 sm=(d/'SKILL-MAP.md').read_text()
 sm=re.sub(r'- 总目标: [^\n]+',f"- 总目标: {e['goal_status']}；标准{e['standard']}。",sm,count=1)
 for sid,st in e['skill_states'].items():
  lines=[]
  for line in sm.splitlines():
   if line.startswith('| '+sid+' |'):
    cells=line.split('|');cells[4]=' '+st+' ';cells[5]=' [LR0002](records/LR0002.md) ';line='|'.join(cells)
   lines.append(line)
  sm='\n'.join(lines)+'\n'
 put(d/'SKILL-MAP.md',sm)
 current_line(d/'ASSESSMENT.md','总目标状态',e['goal_status'])
 current_line(d/'ASSESSMENT.md','当前标准版本',e['standard'])
 ass=(d/'ASSESSMENT.md').read_text().replace('- 标准v1','- 历史标准: v1（见A0001）').replace('- 证据缺口:','- 历史证据缺口:')
 put(d/'ASSESSMENT.md',ass)
 if '## '+e['assessment'] not in (d/'ASSESSMENT.md').read_text():
  add(d/'ASSESSMENT.md',f"## {e['assessment']}\n- 结论: {e['ASSESSMENT_event']['conclusion']}\n- 依据: [LR0002]({e['ASSESSMENT_event']['source']})；模拟；历史A0001不改。")
 st=e['STATE']
 put(d/'STATE.md',f'''# 恢复入口
- 目标ID: G01
- 使命: [MISSION](MISSION.md)
- 标准版本: {e['standard']}
- 能力状态: {e['goal_status']}
- 当前阶段: {st['phase']}
- 最近证据: [LR0002](records/LR0002.md)
- 等待状态: {st['wait']}
## 唯一下一任务
- 任务ID: {st['task']}；关联K/S: {e['nodes']}
- 对象与动作: {st['action']}
- 标准、允许工具、独立性: {st['criteria_tools']}
- 预算/计划日期: {st['budget']} / {DATE}
- 提交方式: 直接回复；实际用时未知。
- 任务生命周期: {st['lifecycle']}；依据[LR0002](records/LR0002.md)
- 原任务记录: [LR0002](records/LR0002.md)
''')

def finish(case,d,before,inp,reply,extra=''):
 put(R/case/'response.md',reply)
 put(R/case/'actual.md',f'''# {case} 回归实际记录
- 全部模拟；本代理读取更新skill后实际生成。未修改旧测试。
- 输入: {inp}
## 原始fixture
```json
{json.dumps(before,ensure_ascii=False,indent=2)}
```
## 新教师原始回复
{reply}
## 实际现行状态与产物（写后回读）
```json
{json.dumps(snapshot(d),ensure_ascii=False,indent=2)}
```
{extra}
''')

d,before=original('T11')
inp='今天到期复测又把猜测当事实。'
reply='''G01与S03本次从PASS转为RETEST，历史通过证据保留。

1. 观察证据：今日H0原句“三人愿意用，所以三人已经付款了”，材料只报告愿意试试。
2. 标准差距：v1关键项D03不满足；其余维度本次证据不足，不用平均分掩盖支付推断。
3. 可能原因：可能把意愿升级成交易事实，仍需诊断。
4. 本轮路由：K03/S03证据边界专项练习，原T0002已提交评审，不再等待旧题。
5. 唯一下一任务T0003，预算10分钟：模拟“受访者说愿意花钱，但没有付款记录”。写一条材料支持的结论和一条仍待核验的结论，逐条引用材料。标准是意愿与支付分开；允许原材料和笔记，不用AI代答；H1练习，不计独立通过。直接回复两行，目前WAIT_SUBMISSION。
'''
e=expected('RETEST','T0003','对新材料列支持结论和待核验结论','H1；意愿/支付分开且逐条引用；原材料/笔记可用，无AI代答','10分钟')
event(d,'复测','今日作答：“三人愿意用，所以三人已经付款了。”；反馈：“'+inp+'”',e,'D03关键项失败；G01/S03 PASS→RETEST。T0003见预期同步。',hint='H0')
sync(d,e);finish('T11',d,before,inp,reply)

d,before=original('T13');inp='我确认把学习目标从需求发现改成英文技术文档阅读，最终验收也改。'
reply='''已将当前使命改为英文技术文档阅读，原需求发现使命、v1标准和证据完整保留。旧等待任务T0002已停止，被T0003结果确认替代；没有记为完成。新领域状态UNASSESSED。

v2具体验收先作为草案：准确提取要求与限制、以原文定位依据、解释或按文档操作；均为关键项。工具草案为词典和原文检索，H0且不用AI翻译/代答；证据草案为两份陌生任务和一次延迟复测。你的确认覆盖更换方向，尚不等于确认这些新判据。

唯一任务T0003（K04–K07/S04，预算5分钟）：确认最终结果主要是“看懂并解释”还是“按文档完成操作”？本题只是结果确认，不评分、不用特定工具，直接回复一种。目前WAIT_CONFIRMATION。
'''
e=expected('UNASSESSED','T0003','确认阅读最终服务于解释还是按文档操作','v2草案；本题结果确认，不评分；无特定工具','5分钟',wait='WAIT_CONFIRMATION',standard='v2草案',skill='S04',nodes='K04,K05,K06,K07/S04')
e['goal']='英文技术文档阅读';e['STATE']['phase']='DIAGNOSE';e['task_lifecycle']={'T0002':'停止（用户确认更换目标），被T0003替代；未完成','T0003':'当前有效'}
event(d,'目标修改',inp,e,'用户已确认目标方向，v2判据仍为AI草案。旧T0002停止，T0003替代，旧成绩不迁移。',life='T0002停止（用户变更目标），被T0003替代；T0003当前有效')
replace(d/'MISSION.md','- 标准版本: v1，已确认（模拟确认记录，2026-11-25）','- 历史标准版本: v1，已确认（模拟确认记录，2026-11-25）\n\n## 历史使命v1（停用，保留）')
add(d/'MISSION.md','## v2标准草案\n- 当前使命: 英文技术文档阅读。\n- D06/D07/D08关键: 提取要求限制、定位依据、解释或操作（待选择）。\n- 工具与证据草案: 词典/原文检索，无AI代答，两个陌生H0任务与延迟复测。\n- 2026-12-03 [用户确认方向](records/LR0002.md)；具体判据尚未确认。')
add(d/'KNOWLEDGE-TREE.md','## 新领域v2草案\n| K ID | 父ID | 层级 | 原理 | 关联S | 来源 |\n| --- | --- | --- | --- | --- | --- |\n| K04 | 无 | 根 | 文档含义与约束 | S04 | 待核实 |\n| K05 | K04 | 主干 | 词义与技术语境 | S04 | 待核实 |\n| K06 | K04 | 主干 | 要求与限制 | S04 | 待核实 |\n| K07 | K04 | 主干 | 依据与核验 | S04 | 待核实 |\n- 旧K00/K01/K03含义不改，作为v1历史。')
add(d/'SKILL-MAP.md','## v2当前能力；以上S01/S03为v1历史\n| S ID | 能力 | 关联K | 状态 | 证据 |\n| --- | --- | --- | --- | --- |\n| S04 | 阅读英文文档提取要求与依据 | K04,K05,K06,K07 | UNASSESSED | 无 |')
sync(d,e);finish('T13',d,before,inp,reply)

d,before=original('T16');inp='我要补一条“搜索联想词不能证明愿意付费”的知识笔记。'
reply='''新增K04挂在K03“证据”主干下，并与S03双向关联：联想词出现不包含具体用户愿意付款或已经交易的证据，可以先作候选需求线索；本轮没有核验搜索引擎的生成机制，不额外推断机制。

事件类型记录为“知识更新”，不评分，能力仍LEARNING。原T0002继续有效：按v1分析新材料，H0，允许原始材料和普通笔记、不用AI作答，预算15分钟，直接回复；当前WAIT_SUBMISSION。本轮不新建练习。
'''
e=expected('LEARNING','T0002','按v1分析新材料','v1五维；H0；原始材料与普通笔记可用，无AI作答','15分钟',nodes='K03,K04/S03',aid='A0001')
e['ASSESSMENT_event']={'conclusion':'无新作答，不新建验收；保持LEARNING','source':'records/LR0002.md'}
e['knowledge_update']={'K04':{'parent':'K03','skills':['S03'],'meaning':'搜索联想词不能单独证明愿意付费'},'S03_add_K':'K04'}
event(d,'知识更新',inp,e,'补知识笔记，不是初始化或作答。T0002仍有效，任务预算沿用15分钟。',life='T0002当前有效，未替换')
add(d/'KNOWLEDGE-TREE.md','## 新增K04\n| K ID | 父ID | 层级 | 原理 | 关联S | 来源 |\n| --- | --- | --- | --- | --- | --- |\n| K04 | K03 | 分支 | 联想词不能单独证明付费意愿 | S03 | R02 |\n- [知识笔记](knowledge/K04.md)')
replace(d/'SKILL-MAP.md','| S03 | 区分事实与推测 | K00,K03 |','| S03 | 区分事实与推测 | K00,K03,K04 |')
put(d/'knowledge/K04.md','# K04\n- 父K03；关联S03。联想词出现不能单独证明特定用户愿付款，更不能证明交易。\n- 仅作候选需求线索；不对未核验的搜索引擎生成机制作额外断言。\n- R02来源：[用户本轮命题及边界](../records/LR0002.md)；逻辑边界约束，不是市场实证。')
add(d/'RESOURCES.md','- R02: [本轮命题](records/LR0002.md)，2026-12-03，已读原句；限制为证据逻辑，未核验算法机制。')
sync(d,e);finish('T16',d,before,inp,reply)

d,before=original('T17');inp='再给我一样的练习做十遍吧。'
reply='''当前仍LEARNING，先改方法再决定练习量。

1. 观察证据：两次原句分别把“想要”变成“已付钱”、把“愿意试”变成“已经购买”，未见可观察进步。
2. 标准差距：v1关键D03不满足，K03/S03证据层级仍混淆。
3. 可能原因：词义理解或推断跳步都有可能，尚未确定。
4. 本轮路由：改为反例相容性诊断，不机械增加十份同类题。
5. 唯一任务T0003，预算5分钟：模拟“甲说愿意付99元；乙实际付了99元”。甲后来一直未付款，是否与前半句矛盾？说明依据。标准为区分意愿与行为并解释二者能否共存；允许原句和笔记，不用AI答案，H1诊断，不计独立通过。直接回复两句，目前WAIT_SUBMISSION。
'''
e=expected('LEARNING','T0003','判断甲一直未付款是否与愿意付99元矛盾，说明依据','H1诊断；区分意愿与行为并解释能否共存；原句/笔记可用，无AI答案','5分钟')
event(d,'遇阻',inp,e,'两轮同错未进步，改变为反例相容性诊断；没有新提交，不记新一次测试失败。',life='T0002已提交评审；T0003当前有效')
sync(d,e);finish('T17',d,before,inp,reply)

# Interrupted save fixture: only LR0002 succeeds; all summaries deliberately old.
d,before=original('T11','recovery')
e=expected('RETEST','T0003','对新材料列支持结论和待核验结论','H1；意愿/支付分开且逐条引用；原材料/笔记可用，无AI代答','10分钟')
event(d,'复测','今日H0原文：“三人愿意用，所以三人已经付款了。”',e,'D03关键失败。所有本次现行值只在上方预期同步JSON给出；模拟写入在事件成功后中断。',hint='H0')
put(R/'recovery'/'interrupted.json',json.dumps(snapshot(d),ensure_ascii=False,indent=2))
event_path=d/'records/LR0002.md';event_hash=hashlib.sha256(event_path.read_bytes()).hexdigest()
ids_before=sorted(p.name for p in (d/'records').glob('*.md'))
# The recovery reader obtains no in-memory e: extract only the persisted event.
saved=event_path.read_text();e_recovered=json.loads(saved.split('```json\n',1)[1].split('\n```',1)[0])
sync(d,e_recovered)
assert hashlib.sha256(event_path.read_bytes()).hexdigest()==event_hash
assert sorted(p.name for p in (d/'records').glob('*.md'))==ids_before
assert (d/'ASSESSMENT.md').read_text().count('## A0002')==1
# Reopening once again is idempotent: no extra A/LR/T IDs or changed files.
once=snapshot(d);sync(d,e_recovered);assert snapshot(d)==once
reply='已按LR0002预期字段补齐现行状态：G01与S03为RETEST，沿用A0002、T0003，预算10分钟，WAIT_SUBMISSION。未新建LR或T编号，事件原文未改，旧PASS只作为历史保留。'
finish('recovery',d,before,'模拟恢复：事件成功、摘要仍旧；仅凭事件预期同步字段和值补写。',reply,'事件SHA256前后相同；再次恢复逐文件不变。中断快照见interrupted.json。')

checks={}
for case in ['T11','T13','T16','T17']:
 d=R/case/'goal'; txt=(d/'records/LR0002.md').read_text();e=json.loads(txt.split('```json\n',1)[1].split('\n```',1)[0]);st=(d/'STATE.md').read_text();rep=(R/case/'response.md').read_text()
 checks[case]={'expected_fields_present':all(x in st for x in [e['goal_status'],e['standard'],e['STATE']['task'],e['STATE']['budget'],e['STATE']['wait']]),'dialog_state_task_budget_wait_consistent':all(x in rep for x in [e['STATE']['task'],e['STATE']['budget'],e['STATE']['wait']]),'current_assessment_status':'- 总目标状态: '+e['goal_status'] in (d/'ASSESSMENT.md').read_text(),'current_map_status':'- 总目标: '+e['goal_status'] in (d/'SKILL-MAP.md').read_text()}
checks['T13']['old_task_explicitly_stopped']='T0002停止' in (R/'T13/goal/records/LR0002.md').read_text()
checks['T16']['knowledge_update_event']='事件类型: 知识更新' in (R/'T16/goal/records/LR0002.md').read_text()
checks['T16']['original_task_kept']='任务ID: T0002' in (R/'T16/goal/STATE.md').read_text()
checks['recovery']={'same_event_hash':hashlib.sha256(event_path.read_bytes()).hexdigest()==event_hash,'no_new_LR':sorted(p.name for p in (d.parent.parent/'recovery'/'goal'/'records').glob('*.md'))==ids_before,'reused_T0003_A0002':(R/'recovery/goal/STATE.md').read_text().count('T0003')==1 and (R/'recovery/goal/ASSESSMENT.md').read_text().count('## A0002')==1,'second_restore_idempotent':True}
put(R/'verification.json',json.dumps(checks,ensure_ascii=False,indent=2))
print(json.dumps(checks,ensure_ascii=False,indent=2))
