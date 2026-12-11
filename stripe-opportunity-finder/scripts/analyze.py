#!/usr/bin/env python3
"""Offline Similarweb import, scope-aware screening, evidence scores and Markdown."""
import argparse
import csv
import gzip
import ipaddress
import io
import json
import math
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

BASE = Path(__file__).resolve().parents[1]
ALIASES = {
    'domain': ['domain', 'referring domain', 'referring domains', 'website', '域', '域名', '外链网站'],
    'industry': ['industry', 'category', '行业', '类别'],
    'global_rank': ['global rank', 'global ranking', '全球排名'],
    'traffic_share': ['traffic share', 'share', '流量份额', '流量占比'],
    'referral_visits': ['referral visits', 'referrals', '推介访问量'],
    'change': ['change', 'change %', 'growth', '变动', '变化'],
    'discovery_status': ['discovery status', 'new', '新发现'],
    'trending_status': ['trending status', 'trending', 'trending websites'],
    'date_range': ['date range', 'period', '日期范围', '时间范围'],
    'geography': ['geography', 'country', '地区'],
    'traffic_type': ['traffic type', 'web source', '流量类型'],
    'source': ['source', 'source url', '来源'],
    'collected_at': ['collected at', '采集日期'],
    'industry_filter': ['industry filter'],
    'include_subdomains': ['include subdomains'],
}
KEYS = {re.sub(r'[\s_\-]+', '', a).lower(): k for k, vals in ALIASES.items() for a in vals + [k]}
WEIGHTS = {'website': {'small_scale':20, 'growth':20, 'checkout':20, 'product_focus':20, 'data_confidence':20},
           'opportunity': {'pain':25, 'frequency':20, 'willingness_to_pay':25, 'competitive_gap':15, 'build_distribution':15}}
SCOPE = ['date_range','geography','traffic_type','industry_filter','include_subdomains']
MISSING = {'', '-', '—', 'n/a', 'na', 'null', 'none', 'unknown'}
_PSL = None

def key(value):
    return KEYS.get(re.sub(r'[\s_\-]+', '', str(value)).lower())

def root_domain(domain):
    global _PSL
    if _PSL is None:
        with gzip.open(BASE/'assets/public_suffix_list.dat.gz', 'rt', encoding='utf8') as f:
            rules=[x.strip() for x in f if x.strip() and not x.startswith('//')]
        _PSL={x.encode('idna').decode('ascii') for x in rules}
    parts=domain.split('.'); size=1
    for i in range(len(parts)):
        suffix='.'.join(parts[i:])
        if '!'+suffix in _PSL:
            size=len(parts)-i-1; break
        if suffix in _PSL: size=max(size,len(parts)-i)
        if i+1<len(parts) and '*.'+'.'.join(parts[i+1:]) in _PSL: size=max(size,len(parts)-i)
    return '.'.join(parts[-(size+1):]) if len(parts)>size else None

def normalize_domain(value):
    s=str(value or '').strip()
    if not s or any(c.isspace() for c in s): return None,None
    try:
        u=urlsplit(s if '://' in s else '//'+s)
        if u.scheme not in ('','http','https') or u.username or u.password: return None,None
        host=(u.hostname or '').rstrip('.').encode('idna').decode('ascii').lower()
        if len(host)>253 or '.' not in host: return None,None
        if not all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',x) for x in host.split('.')): return None,None
        try: ipaddress.ip_address(host); return None,None
        except ValueError: pass
        return host,root_domain(host)
    except (ValueError,UnicodeError): return None,None

def number(value, percent=False, fraction=False):
    if value is None or isinstance(value,bool): return None
    s=str(value).strip().lower()
    if s in MISSING or s in ('new','新','新发现'): return None
    if percent and ',' in s and '.' not in s:return None
    downward=any(x in s for x in ['↓','▼'])
    upward=any(x in s for x in ['↑','▲'])
    s=s.replace('−','-')
    s=re.sub(r'[↑↓▲▼#,%\s+]', '', s)
    try:
        multiplier=1
        if s[-1:] in ('k','m','b'):
            multiplier={'k':1000,'m':1000000,'b':1000000000}[s[-1]];s=s[:-1]
        v=float(s)*multiplier
        if upward and (downward or v<0):return None
        if downward:v=-abs(v)
        if not math.isfinite(v): return None
        return v*100 if percent and fraction and '%' not in str(value) else v
    except ValueError: return None

def flag(value):
    if value is True: return True
    if value is False:return False
    s=str(value).strip().lower()
    if s in ('true','1','yes','new','新','新发现','trending'):return True
    if s in ('false','0','no','否'):return False
    return None

def rows_to_dicts(matrix, formats=None):
    for i,row in enumerate(matrix[:50]):
        if any(key(v)=='domain' for v in row if v is not None):
            headers=[str(v or '').strip() for v in row]
            if len(set(k for v in headers if (k:=key(v)))) != len([v for v in headers if key(v)]):
                raise ValueError('Multiple columns map to one field; rename columns explicitly.')
            result=[]
            for j,values in enumerate(matrix[i+1:],start=i+1):
                if not any(v is not None and v!='' for v in values): continue
                record={h:values[k] if k<len(values) else None for k,h in enumerate(headers) if h}
                if formats: record['__percent_fields']=[h for k,h in enumerate(headers) if k<len(formats[j]) and '%' in formats[j][k]]
                result.append(record)
            return result,i+1
    raise ValueError('No domain header found in first 50 rows. Use --columns mapping or choose the data sheet.')

def read_input(path, sheet=None, columns=None):
    path=Path(path); ext=path.suffix.lower(); meta={'input_name':path.name}
    if ext=='.json':
        value=json.loads(path.read_text(encoding='utf-8-sig'))
        if isinstance(value,dict): rows=value.get('records',[]);meta.update(value.get('metadata',{}))
        else: rows=value
        if not isinstance(rows,list) or any(not isinstance(r,dict) for r in rows): raise ValueError('JSON must contain a list of row objects.')
        if columns: rows=[{columns.get(k,k):v for k,v in r.items()} for r in rows]
        return rows,meta
    if ext in ('.csv','.tsv'):
        raw=path.read_bytes()
        for enc in ('utf-8-sig','utf-16','gb18030'):
            try: text=raw.decode(enc);break
            except UnicodeError: pass
        else: raise ValueError('Unsupported text encoding; convert to UTF-8.')
        try: dialect=csv.Sniffer().sniff(text[:16000],delimiters=',;\t')
        except csv.Error: dialect=csv.excel_tab if ext=='.tsv' else csv.excel
        matrix=list(csv.reader(io.StringIO(text),dialect))
        if columns:
            matrix=[[columns.get(str(x),x) for x in row] if i<50 else row for i,row in enumerate(matrix)]
        rows,meta['header_row']=rows_to_dicts(matrix)
    elif ext=='.xlsx':
        try: from openpyxl import load_workbook
        except ImportError: raise ValueError('XLSX requires openpyxl. Use a Python with openpyxl or uv run --with openpyxl scripts/analyze.py ...') from None
        book=load_workbook(path,read_only=True,data_only=True)
        try:
            if sheet and sheet not in book.sheetnames: raise ValueError('Sheet not found: '+sheet)
            candidates=[]
            for s in ([book[sheet]] if sheet else book.worksheets):
                cells=list(s.iter_rows())
                matrix=[[c.value for c in row] for row in cells]
                if columns:
                    for i in range(min(50,len(matrix))): matrix[i]=[columns.get(str(x),x) for x in matrix[i]]
                try:
                    rows,header=rows_to_dicts(matrix,[[c.number_format for c in row] for row in cells]);candidates.append((s.title,rows,header))
                except ValueError:
                    if sheet: raise
            if len(candidates)!=1: raise ValueError('Expected one data sheet; select --sheet explicitly. Found: '+', '.join(x[0] for x in candidates))
            meta['sheet'],rows,meta['header_row']=candidates[0]
            meta['xlsx_note']='Cached values only; formulas are not executed. Formula cells without cached values are missing.'
        finally: book.close()
    else: raise ValueError('Supported inputs: CSV, TSV, XLSX, JSON; XLS is not supported.')
    return rows,meta

def prepare(rows, metadata):
    records=[]; invalid=[]; index={}; duplicates=0
    for pos,raw in enumerate(rows,start=1):
        r={key(k):v for k,v in raw.items() if key(k)}
        domain,root=normalize_domain(r.get('domain'))
        if not domain: invalid.append({'row':pos,'raw':raw,'reason':'invalid_domain'});continue
        record={'domain':domain,'root_domain':root,'raw':raw,'warnings':[],'conflicts':[], 'observations':[raw]}
        for k in ['industry','date_range','geography','traffic_type','source','collected_at','industry_filter','include_subdomains']:
            record[k]=r.get(k) if r.get(k) not in (None,'') else metadata.get(k)
        record['sources']=[record['source']] if record['source'] else []
        fraction=metadata.get('numeric_percent_unit')=='fraction'
        for k in ['global_rank','traffic_share','change','referral_visits']:
            pct=k in ('traffic_share','change')
            formatted=any(key(f)==k for f in raw.get('__percent_fields',[]))
            record[k]=number(r.get(k),percent=pct,fraction=fraction or formatted)
            if pct and r.get(k) not in (None,'') and '%' not in str(r[k]) and not formatted and metadata.get('numeric_percent_unit') is None and record[k] is not None:
                record['warnings'].append('numeric_percent_unit_unverified:'+k)
        if record['global_rank'] is not None:
            if record['global_rank']<1 or not record['global_rank'].is_integer(): record['global_rank']=None;record['warnings'].append('invalid_rank')
            else: record['global_rank']=int(record['global_rank'])
        if record['traffic_share'] is not None and not 0<=record['traffic_share']<=100: record['traffic_share']=None;record['warnings'].append('invalid_share')
        bound=re.fullmatch(r'\s*(<|≤|>)\s*([0-9.]+)\s*%\s*',str(r.get('traffic_share','')))
        record['traffic_share_bound']={'operator':bound[1],'limit':float(bound[2])} if bound else None
        for k in ['global_rank','traffic_share','change','referral_visits']:
            value=r.get(k)
            if record[k] is None and str(value or '').strip().lower() not in MISSING|{'new','新','新发现'} and value is not None and not (k=='traffic_share' and bound):
                record['warnings'].append('unparsed_'+k+':'+str(value))
        new=str(r.get('change','')).strip().lower() in ('new','新','新发现')
        record['discovery_status']=True if new else flag(r['discovery_status']) if r.get('discovery_status') is not None else None
        record['trending_status']=flag(r['trending_status']) if r.get('trending_status') is not None else None
        if record['global_rank'] is None: record['warnings'].append('rank_missing')
        identity=(domain,*(str(record.get(k)) for k in SCOPE))
        if identity in index:
            duplicates+=1; old=index[identity];old['observations'].append(raw)
            old['warnings']=list(dict.fromkeys(old['warnings']+record['warnings']))
            old['sources']=list(dict.fromkeys(old['sources']+record['sources']))
            if 'traffic_share' not in old['conflicts']:
                before=(old['traffic_share'],old['traffic_share_bound']);after=(record['traffic_share'],record['traffic_share_bound'])
                if before==(None,None):old['traffic_share'],old['traffic_share_bound']=after
                elif after!=(None,None) and before!=after:
                    old['conflicts'].append('traffic_share');old['traffic_share']=None;old['traffic_share_bound']=None
            for k in ['industry','global_rank','change','referral_visits','discovery_status','trending_status']:
                if k in old['conflicts']: continue
                if old[k] is None: old[k]=record[k]
                elif record[k] is not None and old[k]!=record[k]: old['conflicts'].append(k);old[k]=None
            continue
        index[identity]=record;records.append(record)
    for r in records:
        rank=r['global_rank']; change=r['change'];r['discovery_paths']=[]
        if rank is not None and 50000<=rank<=1000000:r['discovery_paths'].append('small')
        if change is not None and change>0:r['discovery_paths'].append('growth')
        if r['discovery_status']:r['discovery_paths'].append('new')
        if r['trending_status']:r['discovery_paths'].append('trending')
    return {'records':records,'invalid':invalid,'duplicates':duplicates,'input_rows':len(rows),'metadata':metadata}

def matches(r,industry=None,rank_min=None,rank_max=None,min_change=None,label=None):
    if industry and industry.casefold() not in str(r.get('industry') or '').casefold():return False
    for bound,check in [(rank_min,lambda x:x>=rank_min),(rank_max,lambda x:x<=rank_max)]:
        if bound is not None and (r['global_rank'] is None or not check(r['global_rank'])):return False
    if min_change is not None and (r['change'] is None or r['change']<min_change):return False
    if label and not r['discovery_status' if label=='new' else 'trending_status']:return False
    return True

def score_card(scores,kind):
    if kind not in WEIGHTS:raise ValueError('Unknown score kind')
    unknown=set(scores)-set(WEIGHTS[kind])
    if unknown:raise ValueError('Unknown scoring dimensions: '+', '.join(sorted(unknown)))
    points=0;coverage=0;dimensions={}
    for k,weight in WEIGHTS[kind].items():
        item=scores.get(k) or {};n=item.get('score')
        if n is None:dimensions[k]={'score':None,'weight':weight};continue
        if isinstance(n,bool) or not isinstance(n,(int,float)) or not math.isfinite(n) or not 0<=n<=5:raise ValueError(k+': score must be 0–5 or null')
        sources=item.get('sources')
        if not item.get('rationale') or not isinstance(sources,list) or not sources or any(not isinstance(x,str) or not x.startswith(('http://','https://')) for x in sources):raise ValueError(k+': rationale and direct source URLs are required')
        if k=='willingness_to_pay' and n>=4 and not item.get('payment_evidence'):raise ValueError('High willingness-to-pay score requires explicit payment evidence')
        points+=n/5*weight;coverage+=weight;dimensions[k]={**item,'weight':weight}
    total=round(points,2) if coverage==100 else None
    grade=None if total is None else ('A' if total>=80 else 'B' if total>=65 else 'C' if total>=50 else 'D')
    return {'total':total,'grade':grade,'known_points':round(points,2),'coverage_weight':coverage,'dimensions':dimensions}

def md(value):
    if value is None:return '待核实'
    return str(value).replace('|','\\|').replace('\n',' ').replace('\r',' ')

def render_report(data,selected,assessments=None,research=''):
    meta=data['metadata'];assessments=assessments or {}
    scopes={};row_scopes={};domain_counts={}
    for r in selected:
        identity=tuple(str(r.get(k)) for k in SCOPE)+(tuple(r.get('sources',[])),)
        if identity not in scopes:scopes[identity]='S'+str(len(scopes)+1)
        row_scopes[id(r)]=scopes[identity]
        domain_counts[r['domain']]=domain_counts.get(r['domain'],0)+1
    if any(domain_counts.get(d,0)>1 for d in assessments):raise ValueError('Domain assessments span multiple reporting scopes; split scopes into separate research runs before scoring.')
    lines=['# Stripe 产品机会研究报告','']
    if meta.get('executive_summary'):lines += [str(meta['executive_summary']),'']
    lines+=['## 研究范围','']
    for k in ['entry_domain','date_range','geography','traffic_type','include_subdomains','industry_filter','source','collected_at','displayed_total','input_name','sheet']:
        value=meta.get(k)
        display=f'[报告来源]({value})' if k=='source' and isinstance(value,str) and value.startswith(('http://','https://')) else md(value)
        lines.append(f'- {k}: {display}')
    lines+=['','### 逐行统计范围与来源','']
    for identity,name in scopes.items():
        links=', '.join(f'[来源{i+1}]({url})' for i,url in enumerate(identity[-1]))
        lines.append(f"- {name}: "+'; '.join(f'{k}={md(v)}' for k,v in zip(SCOPE,identity[:-1]))+'; sources='+links)
    lines+=['', '## 数据覆盖与筛选','',f"- 输入 {data['input_rows']} 条；同统计范围重复 {data['duplicates']} 条；有效记录 {len(data['records'])} 条；无效域名 {len(data['invalid'])} 条；本次筛选保留 {len(selected)} 条。",'- 页面显示总数不代表实际读取总数；不同时间、地区和流量口径不合并计算。','- 小站、增长、新发现是并行线索；排名 50,000–1,000,000 是探索参考范围。','- 推介流量是估算与支付流程线索，不是成功支付、收入或验证需求。','', '## 候选清单','', '|域名|范围/来源|行业|全球排名|推介份额 %|推介变动 %|发现路径|数据问题|网站评分|','|---|---|---|---:|---:|---:|---|---|---|']
    for r in selected:
        assessment=assessments.get(r['domain'],{});card=score_card(assessment.get('website',{}),'website')
        score=f"{card['total']}/100 {card['grade']}" if card['total'] is not None else f"未完成（证据覆盖 {card['coverage_weight']}%）"
        share=r['traffic_share']
        if r.get('traffic_share_bound'):
            b=r['traffic_share_bound'];share=f"{b['operator'].replace('<','&lt;')} {b['limit']}"
        cells=[f"[{r['domain']}](https://{r['domain']})",row_scopes[id(r)],r['industry'],r['global_rank'],share,r['change'],','.join(r['discovery_paths']) or '其他线索',','.join(r['warnings']+['conflict:'+x for x in r['conflicts']]) or '无已发现问题',score]
        lines.append('|'+ '|'.join(md(x) for x in cells)+'|')
    lines+=['','## 评分依据','']
    for domain,assessment in assessments.items():
        if domain not in {r['domain'] for r in selected}:continue
        lines+=['### '+domain,'']
        for kind in ['website','opportunity']:
            card=score_card(assessment.get(kind,{}),kind)
            lines.append(f"- {kind}: {card['total'] if card['total'] is not None else '未完成'}；已知贡献 {card['known_points']}/100；证据覆盖 {card['coverage_weight']}%。未完成分数不分档、不按已知项重新缩放。")
            for k,item in card['dimensions'].items():
                if item['score'] is not None:
                    links=' '.join(f'[来源{i+1}]({url})' for i,url in enumerate(item['sources']))
                    lines.append(f"  - {k}: {item['score']}/5（权重 {item['weight']}）；{md(item['rationale'])} {links}")
                    if item.get('payment_evidence'):lines.append('    - 具体付费证据：'+md(item['payment_evidence']))
    if not assessments:lines.append('尚无人工研究评分证据；两类评分未完成。')
    for r in selected:
        if len(r['observations'])>1:
            lines+=['',f"### 重复观察与冲突原值：{r['domain']} / {row_scopes[id(r)]}",'','```json',json.dumps(r['observations'],ensure_ascii=False,indent=2,default=str),'```']
    if data['invalid']:
        lines+=['','## 无效记录','']
        for r in data['invalid']:lines.append(f"- 输入第 {r['row']} 条：{md(r['raw'].get('domain',r['raw'].get('域')))}；{r['reason']}")
    if research:lines+=['','## 产品、用户证据与机会研究','',research]
    else:lines+=['','## 研究状态','', '仅完成数据整理。产品、价格、用户反馈、竞品、机会评分和验证实验待公开来源研究；不能据此作出开发结论。']
    lines+=['','## 方法限制','', '- Similarweb New 仅表示平台新观察；增长不等于全站增长或收入增长。','- 官网价格与宣传不证明用户付款。单条抱怨是线索。缺少竞品也不证明机会。','- 未公开数据保持未知；不从推介占比反推每站访问量。','- 原始输入、浏览器读取和中间结果仅用于临时分析；本次持久化交付为最终 Markdown。','']
    return '\n'.join(lines)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path);parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--sheet');parser.add_argument('--columns',type=Path,help='JSON mapping export column names to canonical names')
    parser.add_argument('--metadata',type=Path,help='JSON reporting scope; row values take precedence')
    parser.add_argument('--industry');parser.add_argument('--rank-min',type=int);parser.add_argument('--rank-max',type=int)
    parser.add_argument('--min-change',type=float);parser.add_argument('--label',choices=['new','trending'])
    parser.add_argument('--numeric-percent-unit',choices=['points','fraction'])
    parser.add_argument('--assessments',type=Path);parser.add_argument('--research',type=Path,help='Researched Markdown with source links, appended to final report')
    parser.add_argument('--force',action='store_true',help='Replace an existing output only when requested')
    args=parser.parse_args()
    try:
        load=lambda p:json.loads(p.read_text(encoding='utf8')) if p else {}
        inputs=[args.input,args.columns,args.metadata,args.assessments,args.research]
        if any(args.output.resolve()==p.resolve() for p in inputs if p):raise ValueError('Output must not overwrite any supplied source file')
        if args.output.exists() and not args.force:raise ValueError('Output exists; choose a new name or explicitly use --force')
        rows,meta=read_input(args.input,args.sheet,load(args.columns));meta.update(load(args.metadata))
        if args.numeric_percent_unit:meta['numeric_percent_unit']=args.numeric_percent_unit
        data=prepare(rows,meta)
        selected=[r for r in data['records'] if matches(r,args.industry,args.rank_min,args.rank_max,args.min_change,args.label)]
        text=render_report(data,selected,load(args.assessments),args.research.read_text(encoding='utf8') if args.research else '')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(text,encoding='utf8')
        print(json.dumps({'output':str(args.output),'input_rows':data['input_rows'],'valid':len(data['records']),'selected':len(selected),'invalid':len(data['invalid']),'duplicates':data['duplicates']},ensure_ascii=False))
    except (ValueError,OSError,json.JSONDecodeError) as e:
        parser.exit(2,'Error: '+str(e)+'\n')

if __name__=='__main__':main()
