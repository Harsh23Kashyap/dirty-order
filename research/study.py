"""Evaluate the sealed atomic-page model; no hypervisor code executes."""
import hashlib, json, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
METHODS=('clear-before','clear-after','version-ack')
def validate(case):
    n=case['pages']; writes=case['writes']; events=case['events']
    if n not in (1,2) or len(writes)!=n or any(type(w)!=int or not 0<=w<=2 for w in writes):raise ValueError('invalid page/write domain')
    stage=[0]*n; seen=[0]*n
    for event in events:
        parts=event.split(':')
        if len(parts)!=2:raise ValueError('invalid event')
        p=int(parts[0]); op=parts[1]
        if not 0<=p<n:raise ValueError('invalid page')
        if op.startswith('W'):
            if op!=f'W{seen[p]+1}' or seen[p]>=writes[p]:raise ValueError('invalid write ordering')
            seen[p]+=1
        else:
            if stage[p]>=3 or op!='BRE'[stage[p]]:raise ValueError('invalid copy ordering')
            stage[p]+=1
    if stage!=[3]*n or seen!=writes:raise ValueError('incomplete trace')
def run(case,method,receipt=False):
    validate(case)
    if method not in METHODS:raise ValueError('unknown method')
    n=case['pages']; guest=[0]*n; image=[-1]*n; dirty=[True]*n; rows=[]
    for event in case['events']:
        p,op=event.split(':');p=int(p)
        if op.startswith('W'):guest[p]+=1;dirty[p]=True
        elif op=='B' and method=='clear-before':dirty[p]=False
        elif op=='R':image[p]=guest[p]
        elif op=='E':
            if method=='clear-after':dirty[p]=False
            elif method=='version-ack' and image[p]==guest[p]:dirty[p]=False
        if receipt:rows.append(dict(event=event,guest=guest.copy(),snapshot=image.copy(),dirty=dirty.copy()))
    drain=sum(dirty); redundant=sum(d and a==b for d,a,b in zip(dirty,guest,image)); before=image.copy()
    for p in range(n):
        if dirty[p]:image[p]=guest[p]
    result=[sum(a!=b for a,b in zip(guest,image)),drain,redundant,n+drain,image.copy()]
    if receipt:return dict(method=method,events=rows,before_drain=before,guest=guest,final=image,metrics=result)
    return result
def main():
    start=time.perf_counter(); raw=(ROOT/'data/cohort.json').read_bytes();seal=json.loads((ROOT/'data/seal.json').read_text())
    assert hashlib.sha256(raw).hexdigest()==seal['cohort_sha256']
    assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==seal['protocol_sha256']
    cases=json.loads(raw); outputs=[]; unsafe={m:0 for m in METHODS};pair={'lower':0,'equal':0,'higher':0,'excluded':0}; examples={}
    for case in cases:
        methods=[run(case,m) for m in METHODS];outputs.append(methods)
        for m,r in zip(METHODS,methods):unsafe[m]+=bool(r[0])
        a,b=methods[0],methods[2]
        if a[0] or b[0]:pair['excluded']+=1
        else:pair['lower' if b[3]<a[3] else 'higher' if b[3]>a[3] else 'equal']+=1
        if methods[1][0] and b[3]<a[3]:examples.setdefault('lost_update_and_saved_copy',case['id'])
        if methods[1][0]:examples.setdefault('lost_update',case['id'])
        if b[3]<a[3]:examples.setdefault('saved_copy',case['id'])
    encoded=(json.dumps(outputs,separators=(',',':'))+'\n').encode();(ROOT/'data/results.json').write_bytes(encoded)
    summary=dict(cases=len(cases),receipts=len(cases)*3,unsafe_cases=unsafe,paired_copies=pair,examples=examples,cohort_sha256=seal['cohort_sha256'],results_sha256=hashlib.sha256(encoded).hexdigest(),metric_schema=['mismatched_pages','drain_pages','redundant_drain_pages','total_page_copies','final_snapshot'])
    (ROOT/'data/summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    (ROOT/'analysis/execution.json').write_text(json.dumps(dict(command='python research/study.py',seconds=time.perf_counter()-start,summary=summary),indent=2)+'\n')
    print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
