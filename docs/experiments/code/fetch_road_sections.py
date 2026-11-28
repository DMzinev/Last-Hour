# Polite version: wait for the rate limit to lift, then one request per file, decompressing on the fly.
import sys, struct, json, math, time, zlib, urllib.request, urllib.error
sys.path.insert(0, sys.argv[1])
import rzip, zipfile
URL="https://www.research-collection.ethz.ch/server/api/core/bitstreams/c636dbe0-3179-4cf6-9c97-e6d3c1c14f41/content"
UA={'User-Agent':'research-client'}
R=6378137.0
def fwd(lon,lat):
    lam=math.radians(lon); phi=math.radians(lat); th=phi
    for _ in range(50):
        d=(2*th+math.sin(2*th)-math.pi*math.sin(phi))/(2+2*math.cos(2*th))
        th-=d
        if abs(d)<1e-12: break
    return (2*math.sqrt(2)/math.pi)*R*lam*math.cos(th), math.sqrt(2)*R*math.sin(th)
def inv(x,y):
    th=math.asin(max(-1,min(1,y/(math.sqrt(2)*R))))
    return math.degrees(math.pi*x/(2*math.sqrt(2)*R*math.cos(th))), math.degrees(math.asin((2*th+math.sin(2*th))/math.pi))
AREAS={'evros':(26.15,41.05,26.70,41.75),'gabrovo':(25.15,42.70,25.50,43.05),'tsarevo':(27.55,42.05,27.95,42.55)}
BOX={}
for k,(x0,y0,x1,y1) in AREAS.items():
    p=[fwd(x,y) for x in (x0,x1) for y in (y0,y1)]
    BOX[k]=(min(q[0] for q in p),min(q[1] for q in p),max(q[0] for q in p),max(q[1] for q in p))
def probe():
    try:
        with urllib.request.urlopen(urllib.request.Request(URL,headers=dict(UA,Range='bytes=0-0')),timeout=60) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
for attempt in range(16):
    c=probe(); print('probe',attempt,c,flush=True)
    if c in (200,206): break
    time.sleep(90)
else:
    print('STILL RATE LIMITED',flush=True); sys.exit(2)
time.sleep(20)
f=rzip.RangeFile(URL, chunk=1<<20); z=zipfile.ZipFile(f)
info={n.split('.')[-1]:z.getinfo(n) for n in ('2015/GRIP4_ExSet_2015_AADTpred_20240312.shp','2015/GRIP4_ExSet_2015_AADTpred_20240312.dbf')}
class Member:
    def __init__(self, zi):
        start=zi.header_offset; end=start+30+len(zi.filename.encode())+65536+zi.compress_size
        self.r=urllib.request.urlopen(urllib.request.Request(URL,headers=dict(UA,Range='bytes=%d-%d'%(start,end))),timeout=300)
        h=self.r.read(30); nlen,elen=struct.unpack('<HH',h[26:30]); self.r.read(nlen+elen)
        self.d=zlib.decompressobj(-15); self.buf=bytearray(); self.got=0
    def read(self,n):
        while len(self.buf)<n and not self.d.eof:
            raw=self.r.read(1<<20)
            if not raw: break
            self.got+=len(raw); self.buf+=self.d.decompress(raw)
        out=bytes(self.buf[:n]); del self.buf[:n]; return out
    def close(self): self.r.close()
t0=time.time(); hits={}; n=0
s=Member(info['shp']); s.read(100)
while True:
    h=s.read(8)
    if len(h)<8: break
    clen=struct.unpack('>i',h[4:8])[0]*2; c=s.read(clen)
    if len(c)<clen: break
    if struct.unpack('<i',c[:4])[0] in (3,13,23):
        xmin,ymin,xmax,ymax=struct.unpack('<4d',c[4:36])
        for k,(a,b,cx,d) in BOX.items():
            if xmax>=a and xmin<=cx and ymax>=b and ymin<=d:
                nparts,npts=struct.unpack('<2i',c[36:44]); off=44+4*nparts
                xy=struct.unpack('<%dd'%(2*npts),c[off:off+16*npts])
                hits[n]={'area':k,'pts':[[round(v,5) for v in inv(xy[i],xy[i+1])] for i in range(0,2*npts,2)]}
                break
    n+=1
    if n%500000==0: print('shp',n,'hits',len(hits),'MB %.0f'%(s.got/1e6),'s %.0f'%(time.time()-t0),flush=True)
s.close(); print('shp done',n,'hits',len(hits),flush=True)
json.dump(hits,open(sys.argv[2]+'.geom','w'))
time.sleep(30)
s=Member(info['dbf'])
h=s.read(32); nrec,hlen,rlen=struct.unpack('<IHH',h[4:12]); fd=s.read(hlen-32)
names=[]; pos=1
for i in range(0,len(fd)-1,32):
    e=fd[i:i+32]
    if e[0]==0x0d: break
    names.append((e[:11].split(b'\0')[0].decode(),pos,e[16])); pos+=e[16]
want=sorted(hits); wi=0; last=want[-1] if want else -1
for i in range(nrec):
    rec=s.read(rlen)
    if len(rec)<rlen: break
    if wi<len(want) and i==want[wi]:
        for nm,p,l in names:
            v=rec[p:p+l].decode('ascii','replace').strip()
            try: hits[i][nm]=float(v)
            except ValueError: hits[i][nm]=None
        wi+=1
    if i>=last: break
s.close()
json.dump(hits,open(sys.argv[2],'w'))
print('written',len(hits),'records; seconds %.0f'%(time.time()-t0),flush=True)
