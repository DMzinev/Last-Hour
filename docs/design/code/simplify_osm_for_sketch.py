# Turn the OpenStreetMap answer into a few SVG paths for a design sketch (roads, river, towns).
import json, math, sys
W=560.0; LON0,LON1,LAT0,LAT1=26.15,26.70,41.05,41.75
H=W*(LAT1-LAT0)/((LON1-LON0)*math.cos(math.radians(41.4)))
def xy(lat,lon): return ((lon-LON0)/(LON1-LON0)*W,(LAT1-lat)/(LAT1-LAT0)*H)
def dp(pts,tol):
    if len(pts)<3: return pts
    a,b=pts[0],pts[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy) or 1e-9
    k,dmax=0,0
    for i in range(1,len(pts)-1):
        d=abs(dy*(pts[i][0]-a[0])-dx*(pts[i][1]-a[1]))/n
        if d>dmax: k,dmax=i,d
    return pts if False else (dp(pts[:k+1],tol)[:-1]+dp(pts[k:],tol) if dmax>tol else [a,b])
def chain(lines):
    lines=[l[:] for l in lines]; out=[]
    while lines:
        cur=lines.pop()
        grown=True
        while grown:
            grown=False
            for i,l in enumerate(lines):
                if l[0]==cur[-1]: cur=cur+l[1:]
                elif l[-1]==cur[-1]: cur=cur+l[::-1][1:]
                elif l[-1]==cur[0]: cur=l+cur[1:]
                elif l[0]==cur[0]: cur=l[::-1]+cur[1:]
                else: continue
                lines.pop(i); grown=True; break
        out.append(cur)
    return out
def inside(p): return -2<=p[0]<=W+2 and -2<=p[1]<=H+2
def path(ways,tol,minlen):
    segs=[]
    for l in chain(ways):
        pts=[xy(*p) for p in l]
        pts=dp(pts,tol)
        ip=[(round(x),round(y)) for x,y in pts]
        ip=[p for i,p in enumerate(ip) if i==0 or p!=ip[i-1]]
        if len(ip)<2: continue
        if sum(math.hypot(ip[i+1][0]-ip[i][0],ip[i+1][1]-ip[i][1]) for i in range(len(ip)-1))<minlen: continue
        segs.append('M'+' '.join('%d %d'%p for p in ip))
    return ''.join(segs)
d=json.load(open('evros.json'))
groups={'r51':[], 'major':[], 'secondary':[], 'river':[], 'stream':[]}
places=[]
for e in d['elements']:
    t=e.get('tags',{})
    if e['type']=='node':
        places.append((t.get('name:en') or t.get('name'),t.get('place'))+tuple(round(v) for v in xy(e['lat'],e['lon']))); continue
    line=[(round(g['lat'],5),round(g['lon'],5)) for g in e['geometry']]
    if 'highway' in t:
        ref=(t.get('ref') or '')+' '+(t.get('int_ref') or '')
        if 'ΕΟ51' in ref or 'Α21' in ref or ('E 85' in ref and 'D-' not in ref): groups['r51'].append(line)
        elif t['highway']=='secondary': groups['secondary'].append(line)
        else: groups['major'].append(line)
    else:
        nm=(t.get('name:en') or t.get('name') or '')
        (groups['river'] if any(k in nm for k in ('Maritsa','Evros','Meriç','Έβρος')) else groups['stream']).append(line)
out={'width':W,'height':round(H),
     'r51':path(groups['r51'],0.8,3),'major':path(groups['major'],1.2,6),'secondary':path(groups['secondary'],2.2,14),
     'river':path(groups['river'],1.0,4),'stream':path(groups['stream'],2.0,25),'places':places}
json.dump(out,open('evros-sketch.json','w'),ensure_ascii=False)
for k in ('r51','major','secondary','river','stream'): print(k,len(groups[k]),'ways ->',len(out[k]),'chars')
print('height',round(H)); print(places)
# the vertex of road 51 nearest to a point just south of Didymoteicho, for a hand-placed marker
best=None
for l in groups['r51']:
    for la,lo in l:
        dd=math.hypot((la-41.333)*110.57,(lo-26.492)*83.5)
        if best is None or dd<best[0]: best=(dd,)+xy(la,lo)
print('r51 near 41.333,26.492:',[round(v,1) for v in best])
