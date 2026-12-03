"""Read-only packaging/link checks; not a behavioral or learning-effect test."""
from pathlib import Path
import re, sys, hashlib
root=Path(sys.argv[1]).resolve()
required=['SKILL.md','agents/openai.yaml','LICENSE','THIRD-PARTY-NOTICES.md']
required += ['references/'+s+'.md' for s in ['knowledge-tree','teaching-practice','feedback-rules','assessment-rules']]
required += ['templates/'+s+'.md' for s in ['MISSION','KNOWLEDGE-TREE','SKILL-MAP','STATE','RESOURCES','lesson','learning-record','ASSESSMENT']]
errors=[]
for name in required:
 if not (root/name).is_file(): errors.append('Missing '+name)
for p in root.rglob('*'):
 if p.suffix.lower() in {'.html','.css','.js'}: errors.append('Frontend output '+str(p))
 if p.is_file(): p.read_text(encoding='utf-8')
# Template links describe the generated workspace, not template-file relationships.
for p in [root/'SKILL.md',root/'THIRD-PARTY-NOTICES.md',*sorted((root/'references').glob('*.md'))]:
 for target in re.findall(r'\[[^\]]*\]\(([^)]+)\)',p.read_text()):
  if '://' in target or target.startswith('#'):continue
  dest=(p.parent/target.split('#')[0]).resolve()
  if not dest.is_relative_to(root) or not dest.exists():errors.append(f'Broken/escaping link {p.name}: {target}')
if errors:
 print('\n'.join(errors));sys.exit(1)
print(f'PASS: {len(required)} required files, UTF-8, instruction links, no frontend outputs')
for p in sorted(root.rglob('*')):
 if p.is_file():print(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p.relative_to(root)))
