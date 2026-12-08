"""Freeze authored interleavings without computing method outcomes."""
import hashlib, itertools, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
def enumerate_traces(writes):
    def walk(stages, counts, events):
        if all(s == 3 for s in stages) and counts == writes:
            yield events
            return
        for page in range(len(writes)):
            if stages[page] < 3:
                nxt = stages.copy(); nxt[page] += 1
                yield from walk(nxt, counts, events + [f'{page}:{"BRE"[stages[page]]}'])
            if counts[page] < writes[page]:
                nxt = counts.copy(); nxt[page] += 1
                yield from walk(stages, nxt, events + [f'{page}:W{nxt[page]}'])
    yield from walk([0]*len(writes), [0]*len(writes), [])
def main():
    rows=[]
    for pages in (1,2):
        for writes in itertools.product(range(3), repeat=pages):
            for trace in enumerate_traces(list(writes)):
                rows.append(dict(id=len(rows)+1,pages=pages,writes=list(writes),events=trace))
    raw=(json.dumps(rows,separators=(',',':'))+'\n').encode()
    (ROOT/'data/cohort.json').write_bytes(raw)
    seal={'schema':1,'cohort_sha256':hashlib.sha256(raw).hexdigest(),'cases':len(rows),'outcomes_examined':False,'protocol_sha256':hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest(),'seed':'none; exhaustive declared finite domain','stopping_rule':'evaluate all sealed cases once, retain first failures','methods':['clear-before','clear-after','version-ack']}
    (ROOT/'data/seal.json').write_text(json.dumps(seal,indent=2)+'\n')
    print(json.dumps(seal,indent=2))
if __name__=='__main__':main()
