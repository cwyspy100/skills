import csv
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / 'scripts/analyze.py'

class PipelineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if SCRIPT.exists():
            spec = importlib.util.spec_from_file_location('analyze', SCRIPT)
            cls.m = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(cls.m)

    def setUp(self):
        self.assertTrue(SCRIPT.exists(), 'CSV/XLSX research pipeline has not been implemented')
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_domain_keeps_subdomain_and_public_suffix(self):
        self.assertEqual(self.m.normalize_domain('HTTPS://App.Example.CO.UK/path?q=1'), ('app.example.co.uk', 'example.co.uk'))
        self.assertEqual(self.m.normalize_domain('foo.github.io')[1], 'foo.github.io')
        for value in ['Referral', 'not a domain', 'javascript:alert(1)', '127.0.0.1', 'https://u:p@example.com']:
            self.assertEqual(self.m.normalize_domain(value), (None, None))

    def test_csv_header_preamble_and_signed_percent(self):
        p = self.dir / 'input.csv'
        p.write_text('\ufeffSimilarweb report\n域,行业,全球排名,流量份额,变动\nApp.Example.com,Programming and Developer Software,"#50,000",0.40%,↓ 12.5%\nexample.net,Education,-,0.01%,新\n', encoding='utf8')
        rows, meta = self.m.read_input(p)
        data = self.m.prepare(rows, {'date_range':'Aug-Oct 2026'})
        self.assertEqual(len(data['records']), 2)
        self.assertEqual(data['records'][0]['global_rank'], 50000)
        self.assertEqual(data['records'][0]['traffic_share'], .4)
        self.assertEqual(data['records'][0]['change'], -12.5)
        self.assertIsNone(data['records'][1]['change'])
        self.assertTrue(data['records'][1]['discovery_status'])
        self.assertEqual(data['records'][0]['raw']['变动'], '↓ 12.5%')

    def test_excel_percentages_and_sheet_selection(self):
        from openpyxl import Workbook
        w=Workbook(); w.active.title='Notes'; w.active.append(['Report'])
        s=w.create_sheet('Referrals'); s.append(['Domain','Global Rank','Traffic Share','Change'])
        s.append(['app.example.co.uk',100000,.004,-.125]); s['C2'].number_format='0.00%'; s['D2'].number_format='0.0%'
        p=self.dir/'input.xlsx'; w.save(p)
        rows, meta=self.m.read_input(p, sheet='Referrals')
        r=self.m.prepare(rows,{})['records'][0]
        self.assertAlmostEqual(r['traffic_share'],.4)
        self.assertAlmostEqual(r['change'],-12.5)
        self.assertEqual(meta['sheet'],'Referrals')

    def test_scope_aware_dedup_preserves_subdomains_and_conflicts(self):
        rows=[{'domain':'example.com','date_range':'A','change':'10%'}, {'domain':'EXAMPLE.COM','date_range':'A','change':'20%'}, {'domain':'example.com','date_range':'B'}, {'domain':'app.example.com','date_range':'A'}]
        d=self.m.prepare(rows,{})
        self.assertEqual(len(d['records']),3)
        self.assertEqual(d['duplicates'],1)
        self.assertEqual(len(d['records'][0]['observations']),2)
        self.assertIsNone(d['records'][0]['change'])
        self.assertTrue(d['records'][0]['conflicts'])

    def test_unknown_rank_does_not_fail_default_discovery(self):
        d=self.m.prepare([{'domain':'example.com','industry':'Programming and Developer Software','change':'New'}],{})
        r=d['records'][0]
        self.assertIn('new',r['discovery_paths'])
        self.assertIn('rank_missing',r['warnings'])
        self.assertTrue(self.m.matches(r,industry='programming'))
        self.assertFalse(self.m.matches(r,min_change=1))

    def test_missing_evidence_cannot_get_a_grade(self):
        scores={'small_scale':{'score':5,'rationale':'rank', 'sources':['https://example.com/report']}}
        r=self.m.score_card(scores,'website')
        self.assertIsNone(r['total']); self.assertIsNone(r['grade']); self.assertEqual(r['known_points'],20)
        self.assertEqual(r['coverage_weight'],20)

    def test_unknown_labels_and_bounded_share_stay_distinct_from_false_and_exact(self):
        r=self.m.prepare([{'domain':'example.com','traffic_share':'< 0.01%'}],{})['records'][0]
        self.assertIsNone(r['trending_status'])
        self.assertIsNone(r['discovery_status'])
        self.assertIsNone(r['traffic_share'])
        self.assertEqual(r['traffic_share_bound'],{'operator':'<','limit':.01})
        self.assertIn('&lt; 0.01',self.m.render_report({'metadata':{},'input_rows':1,'duplicates':0,'records':[r],'invalid':[]},[r]))

    def test_csv_quoted_multiline_values_keep_original_text(self):
        p=self.dir/'multiline.csv'
        p.write_text('Domain,Notes\nexample.com,"first line\nsecond line"\n')
        rows,_=self.m.read_input(p)
        self.assertEqual(rows[0]['Notes'],'first line\nsecond line')

    def test_json_custom_column_mapping(self):
        p=self.dir/'custom.json';p.write_text(json.dumps([{'Site URL':'example.com'}]))
        rows,_=self.m.read_input(p,columns={'Site URL':'domain'})
        self.assertEqual(self.m.prepare(rows,{})['records'][0]['domain'],'example.com')

    def test_weighted_scores_and_payment_guard(self):
        s={k:{'score':5,'rationale':'source supports judgment','sources':['https://example.com']} for k in ['pain','frequency','willingness_to_pay','competitive_gap','build_distribution']}
        with self.assertRaises(ValueError): self.m.score_card(s,'opportunity')
        s['willingness_to_pay']['payment_evidence']='Users report paying $20 for the existing workaround'
        self.assertEqual(self.m.score_card(s,'opportunity')['total'],100)
        s['pain']['score']=6
        with self.assertRaises(ValueError): self.m.score_card(s,'opportunity')

    def test_conflicting_share_bound_and_exact_value_never_depend_on_order(self):
        rows=[{'domain':'example.com','traffic_share':'< 0.01%'},{'domain':'example.com','traffic_share':'0.2%'}]
        for data in [rows,list(reversed(rows))]:
            r=self.m.prepare(data,{})['records'][0]
            self.assertIn('traffic_share',r['conflicts'])
            self.assertIsNone(r['traffic_share']);self.assertIsNone(r['traffic_share_bound'])

    def test_report_keeps_row_scopes_sources_and_conflicting_raw_values(self):
        rows=[{'domain':'example.com','date_range':'January','source':'https://example.com/jan','change':'10%'},{'domain':'example.com','date_range':'February','source':'https://example.com/feb','change':'20%'},{'domain':'example.com','date_range':'January','source':'https://example.com/jan2','change':'30%'}]
        data=self.m.prepare(rows,{})
        report=self.m.render_report(data,data['records'])
        for value in ['January','February','https://example.com/jan','https://example.com/feb','https://example.com/jan2','10%','30%']:
            self.assertIn(value,report)

    def test_dedup_merges_warnings_with_adopted_values(self):
        d=self.m.prepare([{'domain':'example.com'},{'domain':'example.com','change':'20'}],{})
        self.assertIn('numeric_percent_unit_unverified:change',d['records'][0]['warnings'])

    def test_explicit_unknown_labels_stay_unknown(self):
        for value in ['unknown','N/A','unexpected label',None]:self.assertIsNone(self.m.flag(value))
        self.assertFalse(self.m.flag('false'));self.assertTrue(self.m.flag('New'))

    def test_down_arrow_and_negative_sign_do_not_cancel(self):
        self.assertEqual(self.m.number('↓ -12.5%',percent=True),-12.5)
        self.assertIsNone(self.m.number('0,4%',percent=True))

    def test_report_includes_required_payment_evidence(self):
        d=self.m.prepare([{'domain':'example.com'}],{})
        a={'example.com':{'opportunity':{'willingness_to_pay':{'score':4,'rationale':'verified purchase','sources':['https://example.com'],'payment_evidence':'A user prepaid USD 15 for this exact workflow'}}}}
        self.assertIn('A user prepaid USD 15',self.m.render_report(d,d['records'],a))

    def test_force_does_not_overwrite_any_supplied_source_file(self):
        p=self.dir/'input.json';p.write_text('[{"domain":"example.com"}]')
        for opt in ['research','metadata','assessments','columns']:
            extra=self.dir/(opt+'.md');extra.write_text('{}' if opt!='research' else 'original research')
            before=extra.read_bytes()
            r=subprocess.run([sys.executable,str(SCRIPT),str(p),'--'+opt,str(extra),'--output',str(extra),'--force'],capture_output=True)
            self.assertNotEqual(r.returncode,0);self.assertEqual(extra.read_bytes(),before)

    def test_bad_header_empty_and_invalid_domains_are_reported(self):
        p=self.dir/'bad.csv'; p.write_text('Name,Value\na,b\n')
        with self.assertRaises(ValueError): self.m.read_input(p)
        d=self.m.prepare([{'domain':'Referral'},{'domain':'https://example.com'}],{})
        self.assertEqual(len(d['invalid']),1)
        self.assertEqual(len(d['records']),1)

    def test_cli_produces_only_requested_markdown(self):
        p=self.dir/'input.json'
        p.write_text(json.dumps({'metadata':{'industry_filter':'Programming','date_range':'Aug-Oct 2026','geography':'Worldwide','traffic_type':'All traffic','source':'https://example.com/report','displayed_total':2},'records':[{'domain':'example.com','industry':'Programming','global_rank':'#60,000','change':'↑ 20%'},{'domain':'example.net','industry':'Education'}]}))
        out=self.dir/'final.md'
        r=subprocess.run([sys.executable,str(SCRIPT),str(p),'--industry','Programming','--output',str(out)],capture_output=True,text=True)
        self.assertEqual(r.returncode,0,r.stderr)
        text=out.read_text()
        self.assertIn('example.com',text); self.assertIn('未完成',text); self.assertIn('2',text)
        self.assertEqual(sorted(x.name for x in self.dir.iterdir()),['final.md','input.json'])

if __name__=='__main__': unittest.main()
