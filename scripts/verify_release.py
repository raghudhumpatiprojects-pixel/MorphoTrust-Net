"""Offline verification of published files, notebook cell syntax and source provenance."""
import ast, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def verify():
    ledger=json.loads((ROOT/'SHA256SUMS.json').read_text())
    for name,expected in ledger.items():
        p=(ROOT/name).resolve()
        if not p.is_relative_to(ROOT) or not p.is_file() or sha(p)!=expected:
            raise ValueError(f'Release file missing, unsafe or changed: {name}')
    items=json.loads((ROOT/'protocols/notebook_provenance.json').read_text())
    if len(items)!=23 or len(set(r['path'] for r in items))!=23:
        raise ValueError('Notebook inventory mismatch')
    for r in items:
        p=ROOT/r['path']
        if sha(p)!=r['public_sha256']:raise ValueError(f'Notebook changed: {p.name}')
        n=json.loads(p.read_text())
        for c in n['cells']:
            if c.get('attachments') or c.get('outputs'):raise ValueError('unexpected notebook output/attachment')
            if c['cell_type']=='code':
                ast.parse(''.join(c['source']),filename=str(p))
    model=ROOT/'src/morphotrust_model_v1.py'
    spec=json.loads((ROOT/'protocols/proposed_design_lock.json').read_text())['spec']
    if sha(model)!=spec['model_source_sha256']:raise ValueError('Frozen model hash mismatch')
    ast.parse(model.read_text())
    print(f'PASS: {len(ledger)} release hashes, 23 notebook syntax/provenance checks, exact frozen model hash.')
    return len(ledger)
if __name__=='__main__':verify()
