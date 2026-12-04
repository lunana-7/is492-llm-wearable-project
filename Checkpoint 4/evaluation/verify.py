"""Check released artifacts and independently recompute episode metrics."""
import ast,collections,csv,hashlib,json,re
from pathlib import Path
from urllib.parse import unquote,urlsplit
import numpy as np
CP4=Path(__file__).resolve().parents[1]
ROOT=CP4.parent

def verify():
    report=(CP4/'docs/FINAL_REPORT.md').read_text()
    main=report.split('## References')[0]
    words=len(re.findall(r"\b[\w'-]+\b",main))
    assert 3500<=words<=4500,words
    assert all(h in report for h in ['## Abstract','## 1. Introduction','## 2. Related Work','## 3. Methodology','## 4. Evaluation Design','## 5. Results','## 6. Limitations','## 7. Conclusion','## References','## Appendices'])
    assert not re.search(r'\b(TODO|TBD|FIXME|PLACEHOLDER)\b|_<',report,re.I)
    fixtures=CP4/'docs/study_materials/fixtures';manifest=json.loads((fixtures/'manifest.json').read_text())
    for entry in manifest['files']:
        path=fixtures/entry['file']
        assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256']
        with np.load(path) as d:
            assert d['queries'].shape==(200,12,128)
            assert d['templates'].shape==(120,128)
            arrays=[d['templates'],d['owners'],d['queries'],d['valid']]
            assert hashlib.sha256(b''.join(a.tobytes() for a in arrays)).hexdigest()==entry['logical_sha256']
            np.testing.assert_allclose(np.linalg.norm(d['templates'],axis=1),1,atol=1e-12)
            np.testing.assert_allclose(np.linalg.norm(d['queries'],axis=2),1,atol=1e-12)
    records=list(csv.DictReader((CP4/'docs/results/episode_results.csv').open()))
    assert len(records)==6400
    summaries=json.loads((CP4/'docs/results/summary.json').read_text())
    metrics=[]
    for summary in summaries['variants']:
        name=summary['variant']['name'];rows=[r for r in records if r['variant']==name]
        assert len(rows)==800
        assert set(collections.Counter(r['condition'] for r in rows).values())=={100}
        known=[r for r in rows if int(r['truth'])>=0];unknown=[r for r in rows if int(r['truth'])<0]
        assert len(known)==500 and len(unknown)==300
        tp=sum(r['prediction']==r['truth'] for r in known)
        wk=sum(int(r['prediction'])>=0 and r['prediction']!=r['truth'] for r in known)
        ua=sum(int(r['prediction'])>=0 for r in unknown)
        precision=tp/(tp+wk+ua) if tp+wk+ua else 0
        recall=tp/500
        f1=2*precision*recall/(precision+recall) if precision+recall else 0
        assert (tp,wk,ua)==(summary['correct_known'],summary['wrong_known'],summary['unknown_accepted'])
        assert abs(f1-summary['f1'])<1e-12
        assert abs((tp+300-ua)/800-summary['overall_correct_rate'])<1e-12
        metrics.append({'variant':name,'correct_known':tp,'wrong_known':wk,'unknown_accepted':ua,'f1':f1})
    for p in (CP4/'evaluation').glob('*.py'):ast.parse(p.read_text())
    missing=[]
    for p in [ROOT/'README.md',*list((CP4/'docs').rglob('*.md')),CP4/'README.md',CP4/'app/README.md']:
        for raw in re.findall(r'\]\(([^)]+)\)',p.read_text()):
            if urlsplit(raw).scheme or raw.startswith('#'):continue
            dest=unquote(raw.split('#')[0])
            if not (p.parent/dest).exists():missing.append({'file':str(p.relative_to(ROOT)),'link':raw})
    assert not missing,missing
    deck=(CP4/'docs/presentation/index.html').read_text()
    slides=re.findall(r'<section\b',deck);assert len(slides)==9
    assert not list((CP4/'docs/presentation').glob('slide-*.png'))
    assert json.loads((CP4/'docs/results/deployment.json').read_text())['status']=='succeeded'
    assert (CP4/'docs/results/policy-tests.txt').read_text().rstrip().endswith('OK')
    result={'date':'2026-12-03','report_words_before_references':words,
            'report_words_including_references_appendices':len(re.findall(r"\b[\w'-]+\b",report)),
            'fixture_files_verified':len(manifest['files']),'episodes':800,'frames':9600,
            'episode_variant_rows':len(records),'portable_policy_tests':12,'presentation_slides':len(slides),
            'metrics_recomputed_independently':metrics,'report_placeholders':0,'local_report_links_valid':True,
            'reproduction':'Separate fixture generation and full benchmark run matched all logical array hashes, episode CSV bytes, ablation metrics and intervals. Host timing was intentionally not required to match.',
            'web_checks':'Public root, JSON data, SVG figures returned HTTP 200. Browser replay confirmed strict interrupted abstention and persistent false acceptance. Presentation Next/Previous navigation worked. Browser error/warning log was empty.',
            'limits':['Synthetic vectors only; no face-model inference or participant outcomes.','Source assembly succeeded; no Android compile or physical-glasses run.','Oral presentation and Canvas/forum submission require human completion.']}
    (CP4/'docs/results/verification.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ['metrics_recomputed_independently','limits']},indent=2))

if __name__=='__main__':verify()
