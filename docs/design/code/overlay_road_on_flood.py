# Overlay road 51 (OpenStreetMap) on the observed flood extent of two Copernicus products, and make drawing paths.
import json, math, zipfile, sys
BASE="../local-work/data/"  # run from the repository root; the raw data is kept outside the repository
PROD={'19':('emsr868_del','EMSR868_AOI01_DEL_PRODUCT_observedEventA_v1.json'),'24':('emsr868_m2','EMSR868_AOI01_DEL_MONIT02_observedEventA_v1.json')}
W=560.0; LON0,LON1,LAT0,LAT1=26.15,26.70,41.05,41.75
H=W*(LAT1-LAT0)/((LON1-LON0)*math.cos(math.radians(41.4)))
def xy(lon,lat): return ((lon-LON0)/(LON1-LON0)*W,(LAT1-lat)/(LAT1-LAT0)*H)
def dp(p,tol):
    if len(p)<3: return p
    a,b=p[0],p[-1]; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy) or 1e-9; k,dm=0,0
    for i in range(1,len(p)-1):
        d=abs(dy*(p[i][0]-a[0])-dx*(p[i][1]-a[1]))/n
        if d>dm: k,dm=i,d
    return dp(p[:k+1],tol)[:-1]+dp(p[k:],tol) if dm>tol else [a,b]
def area(r): return abs(sum(r[i][0]*r[i+1][1]-r[i+1][0]*r[i][1] for i in range(len(r)-1)))/2
def inside(pt,ring):
    x,y=pt; c=False
    for i in range(len(ring)-1):
        (x1,y1),(x2,y2)=ring[i],ring[i+1]
        if (y1>y)!=(y2>y) and x<(x2-x1)*(y-y1)/(y2-y1)+x1: c=not c
    return c
osm=json.load(open('evros.json'))
r51=[]
for e in osm['elements']:
    t=e.get('tags',{})
    if e['type']=='way' and 'highway' in t:
        ref=(t.get('ref') or '')+' '+(t.get('int_ref') or '')
        if 'ΕΟ51' in ref or 'Α21' in ref or ('E 85' in ref and 'D-' not in ref):
            r51.append(([(g['lon'],g['lat']) for g in e['geometry']], t.get('bridge')=='yes', t.get('name:en') or t.get('name') or ref.strip()))
out={}
for day,(folder,name) in PROD.items():
    gj=json.loads(zipfile.ZipFile(BASE+folder+'/pkg.zip').read(name))
    feats=gj['features']; crs=gj.get('crs',{}).get('properties',{}).get('name')
    polys=[]
    for f in feats:
        g=f['geometry']
        for poly in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']):
            polys.append([[(c[0],c[1]) for c in ring] for ring in poly])
    xs=[p[0] for poly in polys for p in poly[0]]; ys=[p[1] for poly in polys for p in poly[0]]
    props=feats[0]['properties']
    print('day',day,'| crs',crs,'| features',len(feats),'| polygons',len(polys),'| bbox lon %.3f-%.3f lat %.3f-%.3f'%(min(xs),max(xs),min(ys),max(ys)))
    print('   properties of one feature:',{k:props[k] for k in list(props)[:8]})
    boxes=[(min(p[0] for p in poly[0]),min(p[1] for p in poly[0]),max(p[0] for p in poly[0]),max(p[1] for p in poly[0])) for poly in polys]
    def wet(pt):
        for poly,b in zip(polys,boxes):
            if b[0]<=pt[0]<=b[2] and b[1]<=pt[1]<=b[3] and inside(pt,poly[0]) and not any(inside(pt,h) for h in poly[1:]): return True
        return False
    # sample road 51 every 10 m
    total=0.0; onbridge=0.0; runs=[]; cur=None
    for line,bridge,nm in r51:
        for (a,b) in zip(line[:-1],line[1:]):
            seg=math.hypot((b[0]-a[0])*83500,(b[1]-a[1])*110570); n=max(1,int(seg/10))
            for i in range(n):
                t=(i+0.5)/n; pt=(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t)
                if wet(pt):
                    total+=seg/n; onbridge+=seg/n if bridge else 0
                    if cur and math.hypot((pt[0]-cur[-1][0])*83500,(pt[1]-cur[-1][1])*110570)<60: cur.append(pt)
                    else:
                        cur=[pt]; runs.append(cur)
    # merge runs (the two carriageways and way breaks give several runs for one place)
    places=[]
    for r in runs:
        c=(sum(p[0] for p in r)/len(r),sum(p[1] for p in r)/len(r))
        for pl in places:
            if math.hypot((c[0]-pl['c'][0])*83500,(c[1]-pl['c'][1])*110570)<700: pl['runs'].append(r); break
        else: places.append({'c':c,'runs':[r]})
    print('   road 51 under observed water: %.0f m of road line in total (%.0f m on bridges), in %d places'%(total,onbridge,len(places)))
    for pl in places:
        m=sum(10*len(r) for r in pl['runs'])
        print('     near lat %.4f lon %.4f: about %d m of line, sketch x %.0f y %.0f'%(pl['c'][1],pl['c'][0],m,*xy(*pl['c'])))
    # drawing paths
    segs=[]
    for poly in polys:
        ring=[xy(*p) for p in poly[0]]
        if area(ring)<5: continue
        k=max(range(len(ring)),key=lambda i: math.hypot(ring[i][0]-ring[0][0],ring[i][1]-ring[0][1]))
        ring=dp(ring[:k+1],1.1)[:-1]+dp(ring[k:],1.1); ip=[(round(x),round(y)) for x,y in ring]; ip=[p for i,p in enumerate(ip) if i==0 or p!=ip[i-1]]
        if len(ip)>=4: segs.append('M'+' '.join('%d %d'%p for p in ip)+'Z')
    cut=''.join('M'+' '.join('%.0f %.0f'%xy(*p) for p in (r[0],r[-1])) for pl in places for r in pl['runs'] if len(r)>=2)
    out[day]={'water':''.join(segs),'cut':cut,'total_m':round(total),'bridge_m':round(onbridge),'places':[{'lat':round(pl['c'][1],4),'lon':round(pl['c'][0],4),'m':sum(10*len(r) for r in pl['runs'])} for pl in places]}
    print('   water path chars',len(out[day]['water']),'| cut path chars',len(cut))
json.dump(out,open('flood-sketch.json','w'))
