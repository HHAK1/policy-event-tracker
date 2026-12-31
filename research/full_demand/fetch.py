"""CEPII BACI HS92 V202601 full year members; frozen 2015–16 product-destination universe."""
from pathlib import Path
import urllib.request,struct,zlib,hashlib,time,csv,gzip,sys,json,concurrent.futures,collections
import pandas as pd
P=Path(__file__).resolve().parent; R=P.parent; U='https://www.cepii.fr/DATA_DOWNLOAD/baci/data/BACI_HS92_V202601.zip'; D=P/'raw'
EX={51,268,398,417,498,688,807}
if (D/'baseline.csv.gz').exists():
 b=pd.read_csv(D/'baseline.csv.gz',dtype={'hs92':str}).rename(columns={'hs92':'hs1992','mass':'value_thousand_usd'})
else:
 b=pd.concat([pd.read_csv(R/f'demand_inputs/exports_{y}.csv.gz',dtype={'hs1992':str}) for y in (2015,2016)])
 b=b[b.exporter==51].groupby(['hs1992','destination'],as_index=False).value_thousand_usd.sum()
b=b[~b.destination.isin(EX)&(b.value_thousand_usd>0)]
keys={(str(j).encode(),k.zfill(6).encode()) for k,j in b[['hs1992','destination']].itertuples(index=False,name=None)}
print('Fixed pre-period pairs',len(keys),flush=True)
def getrange(a,b=None):
 req=urllib.request.Request(U,headers={'Range':f'bytes={a}-{b}' if b is not None else f'bytes={a}'})
 r=urllib.request.urlopen(req,timeout=160)
 assert r.status==206,r.status
 if b is not None:assert r.headers['Content-Range'].startswith(f'bytes {a}-{b}/'),r.headers
 return r
with getrange('-65536') as r:
 tail=r.read(); at=tail.rfind(b'PK\x05\x06'); end=struct.unpack_from('<4s4H2LH',tail,at);size,off=end[-3:-1]
with getrange(off,off+size-1) as r:d=r.read()
pos=0; members={}
while pos<len(d):
 a=struct.unpack_from('<4s6H3L5H2L',d,pos);assert a[0]==b'PK\x01\x02';n,e,c=a[10:13];name=d[pos+46:pos+46+n].decode();members[name]=(a[8],a[9],a[-1],a[7],a[4]);pos+=46+n+e+c
def fetch(y):
 name=f'BACI_HS92_Y{y}_V202601.csv'; compressed,uncompressed,offset,crc,method=members[name]
 dst=D/f'full_{y}.csv.gz'; meta=D/f'full_{y}.json'
 if dst.exists() and meta.exists():return
 with getrange(offset,offset+29) as r: h=struct.unpack('<4s5H3L2H',r.read())
 assert h[0]==b'PK\x03\x04' and method==8
 begin=offset+30+h[-1]+h[-2];finish=begin+compressed-1
 de=zlib.decompressobj(-15);carry=b'';seen=0;crc_actual=0;hh=hashlib.sha256();tot=0;matched=0;agg={};dest=collections.Counter();ts=time.time()
 ex={str(i).encode() for i in EX}
 def process(lines):
  nonlocal tot,matched
  for line in lines:
   if not line or line.startswith(b't,'):continue
   tot+=1
   fields=line.split(b',')
   if len(fields)!=6:raise ValueError(fields)
   _,i,j,k,v,q=fields
   if i in ex:continue
   dest[j]+=1
   key=(j,k)
   if key not in keys:continue
   matched+=1;v=float(v)
   a=agg.setdefault(key,[0.,0.,0.,0]);a[0]+=v;a[3]+=1
   try:
    q=float(q)
    if q>0 and q==q:a[1]+=q;a[2]+=v
   except ValueError:pass
 print(y,'downloading',round(compressed/1e6,1),'MB',flush=True)
 # Bounded verified ranges; proxy can truncate large responses. Cache chunks to retry safely.
 for lo in range(begin,finish+1,8*1024*1024):
  hi=min(finish,lo+8*1024*1024-1); chunk=D/f'{y}_{lo}_{hi}.bin'
  if chunk.exists() and chunk.stat().st_size==hi-lo+1: part=chunk.read_bytes()
  else:
   for attempt in range(4):
    try:
     with getrange(lo,hi) as r:part=r.read()
     assert len(part)==hi-lo+1,(len(part),hi-lo+1)
     chunk.write_bytes(part);break
    except Exception as exc:
     print(y,'retry',lo,str(exc),flush=True)
     if attempt==3:raise
   # Only verified complete ranges are used.
  seen+=len(part);hh.update(part);dd=de.decompress(part);crc_actual=zlib.crc32(dd,crc_actual);lines=(carry+dd).split(b'\n');carry=lines.pop();process(lines)
  print(y,seen//1024//1024,'MiB',round(time.time()-ts),'s',flush=True)
 if carry:process([carry])
 assert seen==compressed and crc_actual==crc and de.eof,(seen,compressed,crc_actual,crc,de.eof)
 with gzip.open(dst.with_suffix('.part'),'wt') as f:
  w=csv.writer(f);w.writerow(['hs92','destination','value','quantity_observed_tonnes','quantity_value','suppliers','destination_rows'])
  for j,k in sorted(keys):
   a=agg.get((j,k),[0.,0.,0.,0]);w.writerow([k.decode(),j.decode(),*a,dest[j]])
 dst.with_suffix('.part').rename(dst)
 meta.write_text(json.dumps(dict(year=y,source=U,member=name,compressed_range=[begin,finish],compressed_sha256=hh.hexdigest(),zip_crc32=f'{crc:08x}',full_rows=tot,matched_external_rows=matched,fixed_pairs=len(keys),positive_pairs=len(agg),destinations=len(dest),output_sha256=hashlib.sha256(dst.read_bytes()).hexdigest()),indent=2))
 print(y,'complete',tot,matched,len(agg),round(time.time()-ts),flush=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:
 list(e.map(fetch,[int(y) for y in sys.argv[1:]] or [2017,2019,2021,2023]))
