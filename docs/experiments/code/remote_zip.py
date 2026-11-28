# Read a remote zip through HTTP range requests, so that only the needed parts are downloaded.
import io, sys, urllib.request, zipfile
class RangeFile(io.RawIOBase):
    def __init__(self, url, chunk=8<<20):
        self.url=url; self.pos=0; self.chunk=chunk; self.buf=b''; self.bufstart=0; self.fetched=0
        req=urllib.request.Request(url, headers={'Range':'bytes=0-0','User-Agent':'research-client'})
        with urllib.request.urlopen(req, timeout=60) as r:
            self.size=int(r.headers['Content-Range'].split('/')[1])
    def seekable(self): return True
    def readable(self): return True
    def tell(self): return self.pos
    def seek(self, off, whence=0):
        self.pos = off if whence==0 else self.pos+off if whence==1 else self.size+off
        return self.pos
    def _get(self, start, n):
        end=min(self.size, start+n)-1
        req=urllib.request.Request(self.url, headers={'Range':'bytes=%d-%d'%(start,end),'User-Agent':'research-client'})
        with urllib.request.urlopen(req, timeout=120) as r:
            data=r.read()
        self.fetched+=len(data); return data
    def read(self, n=-1):
        if n<0: n=self.size-self.pos
        out=b''
        while n>0 and self.pos<self.size:
            if not (self.bufstart<=self.pos<self.bufstart+len(self.buf)):
                self.bufstart=self.pos; self.buf=self._get(self.pos, max(self.chunk, 0))
            i=self.pos-self.bufstart; part=self.buf[i:i+n]
            out+=part; self.pos+=len(part); n-=len(part)
        return out
    def readinto(self, b):
        d=self.read(len(b)); b[:len(d)]=d; return len(d)
