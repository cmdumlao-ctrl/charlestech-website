"""Check the shared public catalogue against the homepage; fail on drift."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
html=(root/'index.html').read_text(encoding='utf-8')
apps=json.loads(re.search(r'const apps\s*=\s*(\[[\s\S]*?\n\]);',html).group(1))
catalogue=json.loads((root/'application-catalogue.json').read_text(encoding='utf-8'))
assert catalogue['schema']==1
rows=catalogue['applications']
assert len({a['id'] for a in rows})==len(rows)
assert [(a['id'],a['name'],a['category'],a['platforms']) for a in rows]==[(a[0],a[1],a[2],a[5]) for a in apps], 'Update application-catalogue.json whenever homepage catalogue changes'
assert all(re.fullmatch(r'cmdumlao-ctrl/[A-Za-z0-9_.-]+',a['repository']) for a in rows)
print('Shared application catalogue validated:',len(rows),'applications')
