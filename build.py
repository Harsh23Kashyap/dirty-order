"""Build the static site from reviewed source and sealed study data."""
from pathlib import Path
import shutil
ROOT=Path(__file__).resolve().parent
for name in ('cohort.json','results.json','summary.json','seal.json'):
 assert (ROOT/'site/data'/name).read_bytes()==(ROOT/'data'/name).read_bytes(),name
assert (ROOT/'site/PROTOCOL.md').read_bytes()==(ROOT/'PROTOCOL.md').read_bytes()
if (ROOT/'website').exists():shutil.rmtree(ROOT/'website')
shutil.copytree(ROOT/'site',ROOT/'website')
(ROOT/'website/404.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — Dirty Order</title><body><h1>This page is not in the study.</h1><p><a href="/dirty-order/">Return to Dirty Order</a></p></body></html>\n')
print('Built',len([p for p in (ROOT/'website').rglob('*') if p.is_file()]),'static files')
