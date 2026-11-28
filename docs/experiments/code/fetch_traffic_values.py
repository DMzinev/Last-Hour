# Values only: two spaced requests (the archive's index, then the attribute table), merged with the saved geometry.
import sys, struct, json, time, zlib, urllib.request, urllib.error
URL="https://www.research-collection.ethz.ch/server/api/core/bitstreams/c636dbe0-3179-4cf6-9c97-e6d3c1c14f41/content"
SIZE=3293897250; UA={'User-Agent':'research-client'}; NAME=b'2015/GRIP4_ExSet_2015_AADTpred_20240312.dbf'
def get(a,b,stream=False):
    r=urllib.request.urlopen(urllib.request.Request(URL,headers=dict(UA,Range='bytes=%d-%d'%(a,b))),timeout=300)
    return r if stream else r.read()
tail=None
for attempt in range(14):
    try:
        tail=get(SIZE-(1<<20),SIZE-1); print('index fetched on attempt',attempt,flush=True); break
    except urllib.error.HTTPError as e:
        print('attempt',attempt,e.code,flush=True); time.sleep(180)
if tail is None: print('STILL RATE LIMITED'); sys.exit(2)
base=SIZE-len(tail); i=tail.rfind(b'PK\x05\x06'); cdsize,cdoff=struct.unpack('<II',tail[i+12:i+20]); p=cdoff-base; off=csize=None
while tail[p:p+4]==b'PK\x01\x02':
    cs,us,nl,el,cl=struct.unpack('<IIHHH',tail[p+20:p+34]); lo=struct.unpack('<I',tail[p+42:p+46])[0]; nm=tail[p+46:p+46+nl]
    if nm==NAME: off,csize=lo,cs
    p+=46+nl+el+cl
print('member offset',off,'packed',csize,flush=True)
time.sleep(120)
hits=json.load(open(sys.argv[1]+'.geom')); want=sorted(int(k) for k in hits); last=want[-1]
r=None
for attempt in range(8):
    try: r=get(off,off+30+len(NAME)+65536+csize,stream=True); break
    except urllib.error.HTTPError as e: print('table attempt',attempt,e.code,flush=True); time.sleep(240)
if r is None: print('STILL RATE LIMITED'); sys.exit(2)
h=r.read(30); nlen,elen=struct.unpack('<HH',h[26:30]); r.read(nlen+elen)
d=zlib.decompressobj(-15); buf=bytearray()
def read(n):
    global buf
    while len(buf)<n and not d.eof:
        raw=r.read(1<<20)
        if not raw: break
        buf+=d.decompress(raw)
    out=bytes(buf[:n]); del buf[:n]; return out
hh=read(32); nrec,hlen,rlen=struct.unpack('<IHH',hh[4:12]); fd=read(hlen-32)
names=[]; pos=1
for j in range(0,len(fd)-1,32):
    e=fd[j:j+32]
    if e[0]==0x0d: break
    names.append((e[:11].split(b'\0')[0].decode(),pos,e[16])); pos+=e[16]
wi=0; t0=time.time()
for k in range(nrec):
    rec=read(rlen)
    if len(rec)<rlen: break
    if wi<len(want) and k==want[wi]:
        for nm,q,l in names:
            v=rec[q:q+l].decode('ascii','replace').strip()
            try: hits[str(k)][nm]=float(v)
            except ValueError: hits[str(k)][nm]=None
        wi+=1
    if k>=last: break
r.close(); json.dump(hits,open(sys.argv[1],'w'))
print('written',len(hits),'with values',wi,'seconds %.0f'%(time.time()-t0),flush=True)
