"""Output multipliers of one country from Eurostat's symmetric input-output table (domestic uses).

In:  the JSON answer of table naio_10_cp1700 for one country (unit MIO_EUR, stk_flow DOM)
Out: for each product group, the Leontief (type I) output multiplier: the total output that one euro of
     final demand for that product calls for in the national economy, itself included.
Method: A = Z / x (inputs per euro of output), L = (I - A)^-1, multiplier = column sums of L.
"""
import json, sys
import numpy as np

def table(path, year):
    d = json.load(open(path)); dims = d['id']; size = d['size']
    idx = {k: d['dimension'][k]['category']['index'] for k in dims}
    lab = {k: d['dimension'][k]['category'].get('label', {}) for k in dims}
    mult = [1] * len(dims)
    for i in range(len(dims) - 2, -1, -1): mult[i] = mult[i + 1] * size[i + 1]
    pos = {k: dims.index(k) for k in dims}
    def get(use, ava):
        key = idx['prd_use'][use] * mult[pos['prd_use']] + idx['prd_ava'][ava] * mult[pos['prd_ava']] + idx['time'][year] * mult[pos['time']]
        return d['value'].get(str(key))
    return idx, lab, get

path, year = sys.argv[1], sys.argv[2]
idx, lab, get = table(path, year)
prods = [c for c in sorted(idx['prd_ava'], key=lambda c: idx['prd_ava'][c]) if c.startswith('CPA_') and c != 'CPA_TOTAL' and c in idx['prd_use']]
out_row = 'P1' if 'P1' in idx['prd_ava'] else 'TS_BP'
x = np.array([get(p, out_row) or 0.0 for p in prods], dtype=float)
Z = np.array([[get(u, a) or 0.0 for u in prods] for a in prods], dtype=float)
keep = x > 0
A = np.zeros_like(Z); A[:, keep] = Z[:, keep] / x[keep]
L = np.linalg.inv(np.eye(len(prods)) - A)
m = L.sum(axis=0)
print(f'{path} {year}: {len(prods)} product groups, output row {out_row}, total output {x.sum():,.0f} M EUR, intermediate share {Z.sum()/x.sum():.2f}')
print(f'multipliers: min {m[keep].min():.2f}, median {np.median(m[keep]):.2f}, max {m[keep].max():.2f}')
for code in ('CPA_A01', 'CPA_C10-12', 'CPA_F', 'CPA_G46', 'CPA_G47', 'CPA_H49', 'CPA_I'):
    if code in prods:
        i = prods.index(code); print(f'  {code:11s} {lab["prd_ava"].get(code, "")[:60]:60s} output {x[i]:9,.0f}  multiplier {m[i]:.2f}')
json.dump({p: {'label': lab['prd_ava'].get(p, ''), 'output_meur': float(x[i]), 'multiplier': round(float(m[i]), 3) if keep[i] else None} for i, p in enumerate(prods)}, open(path.replace('.json', f'-{year}-multipliers.json'), 'w'), indent=1, ensure_ascii=False)
