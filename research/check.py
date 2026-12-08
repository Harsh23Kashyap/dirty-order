"""Independent position-based oracle for the finite event cohort."""
import copy, hashlib, itertools, json, math, tempfile, subprocess, sys, shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def oracle(case,method):
    states=[]
    for p in range(case['pages']):
        positions={op:i for i,event in enumerate(case['events']) for page,op in [event.split(':')] if int(page)==p}
        wp=[i for op,i in positions.items() if op.startswith('W')]
        current=len(wp); copied=sum(i<positions['R'] for i in wp)
        if method==0:drain=any(i>positions['B'] for i in wp)
        elif method==1:drain=any(i>positions['E'] for i in wp)
        else:drain=any(i>positions['R'] for i in wp)
        states.append((current,current if drain else copied,drain,drain and current==copied))
    return [sum(g!=s for g,s,_,_ in states),sum(d for _,_,d,_ in states),sum(r for _,_,_,r in states),case['pages']+sum(d for _,_,d,_ in states),[s for _,s,_,_ in states]]
def main():
    (ROOT/'analysis').mkdir(exist_ok=True)
    cases=json.loads((ROOT/'data/cohort.json').read_text());results=json.loads((ROOT/'data/results.json').read_text());seal=json.loads((ROOT/'data/seal.json').read_text());summary=json.loads((ROOT/'data/summary.json').read_text())
    assert hashlib.sha256((ROOT/'data/cohort.json').read_bytes()).hexdigest()==seal['cohort_sha256']
    assert hashlib.sha256((ROOT/'data/results.json').read_bytes()).hexdigest()==summary['results_sha256']
    expected=sum(math.factorial(3*n+sum(ws))//(6**n*math.prod(math.factorial(w) for w in ws)) for n in (1,2) for ws in itertools.product(range(3),repeat=n))
    assert expected==len(cases)==len(results)==37835
    assert len({tuple(c['events']) for c in cases})==expected
    fields=0
    for c,methods in zip(cases,results):
        for m,actual in enumerate(methods):
            assert actual==oracle(c,m),(c['id'],m,actual,oracle(c,m));fields+=4+c['pages']
    from study import run,validate,METHODS
    known=[(['0:B','0:R','0:E'],[0],[[0,0,0,1,[0]]]*3),(['0:B','0:R','0:W1','0:E'],[1],[[0,1,0,2,[1]],[1,0,0,1,[0]],[0,1,0,2,[1]]]),(['0:B','0:W1','0:R','0:E'],[1],[[0,1,1,2,[1]],[0,0,0,1,[1]],[0,0,0,1,[1]]]),(['0:W1','0:B','0:R','0:E'],[1],[[0,0,0,1,[1]]]*3),(['0:B','0:R','0:E','0:W1'],[1],[[0,1,0,2,[1]]]*3)]
    for ev,w,want in known:
        c=dict(pages=1,writes=w,events=ev)
        assert [run(c,m) for m in METHODS]==want
    bad=[dict(pages=0,writes=[],events=[]),dict(pages=1,writes=[0],events=['0:R','0:B','0:E']),dict(pages=1,writes=[1],events=['0:B','0:R','0:E']),dict(pages=1,writes=[0],events=['1:B']),dict(pages=1,writes=[1],events=['0:W2','0:B','0:R','0:E']),dict(pages=1,writes=[0],events=['0:B','0:R','0:E','0:E'])]
    for c in bad:
        try:validate(c)
        except (ValueError,IndexError):pass
        else:raise AssertionError('invalid trace accepted')
    base=results[897][0];target=oracle(cases[897],0);mutants=[]
    for field in range(5):
        x=copy.deepcopy(base)
        if field==4:x[4][0]+=1
        else:x[field]+=1
        assert x!=target;mutants.append(field)
    with tempfile.TemporaryDirectory() as temp:
        p=Path(temp);(p/'research').mkdir();(p/'data').mkdir();(p/'analysis').mkdir()
        shutil.copy(ROOT/'research/study.py',p/'research/study.py');shutil.copy(ROOT/'PROTOCOL.md',p/'PROTOCOL.md')
        for name in ('cohort.json','seal.json'):shutil.copy(ROOT/'data'/name,p/'data'/name)
        subprocess.run([sys.executable,str(p/'research/study.py')],check=True,capture_output=True)
        for name in ('results.json','summary.json'):assert (p/'data'/name).read_bytes()==(ROOT/'data'/name).read_bytes()
    report=dict(cases=len(cases),receipts=len(cases)*3,scalar_and_final_page_fields_checked=fields,cohort_count_by_independent_factorial_formula=expected,duplicate_traces=0,hand_cases=len(known),invalid_cases_rejected=len(bad),corrupted_fields_detected=len(mutants),same_environment_replay='results and summary byte-identical; original retained',oracle='independent event positions and last-write/read ordering; no scorer import for cohort oracle',passed=True)
    (ROOT/'analysis/validation.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
