
"""Freeze paired RNA reads by the published name-hash rule; no quality editing."""
from pathlib import Path
import argparse,gzip,hashlib,json,sys,zlib,os
p=argparse.ArgumentParser();p.add_argument('--r1',type=Path,required=True);p.add_argument('--r2',type=Path,required=True);p.add_argument('--full-pairs',type=int,required=True);p.add_argument('--expected-pairs',type=int,required=True);p.add_argument('--output-prefix',type=Path,required=True);a=p.parse_args()
if a.full_pairs<1 or a.expected_pairs<1:p.error('Pair counts must be positive')
out=[Path(str(a.output_prefix)+'_'+str(i)+'.fastq.gz') for i in [1,2]]
for f in out:
 if f.exists():raise FileExistsError(f)
a.output_prefix.parent.mkdir(parents=True,exist_ok=True)
def reader(path):
 with path.open('rb') as f:magic=f.read(2)
 return gzip.open(path,'rb') if magic==bytes([31,139]) else path.open('rb')
def name(h):
 v=h[1:].split()[0]
 return v[:-2] if v.endswith((b'/1',b'/2')) else v
threshold=min(1<<64,a.expected_pairs*(1<<64)//a.full_pairs)
n=bases=kept=selected_bases=0;stream_hash=[hashlib.sha256(),hashlib.sha256()]
with reader(a.r1) as r1,reader(a.r2) as r2,out[0].open('xb') as o1,out[1].open('xb') as o2,gzip.GzipFile(filename='',fileobj=o1,mode='wb',mtime=0,compresslevel=3) as g1,gzip.GzipFile(filename='',fileobj=o2,mode='wb',mtime=0,compresslevel=3) as g2:
 while True:
  h1=r1.readline();h2=r2.readline()
  if not h1:
   if h2:raise ValueError('Mate counts differ')
   break
  x=[h1,r1.readline(),r1.readline(),r1.readline()];y=[h2,r2.readline(),r2.readline(),r2.readline()]
  for r in [x,y]:
   if not r[0].startswith(b'@') or not r[2].startswith(b'+') or not r[3] or len(r[1].rstrip())!=len(r[3].rstrip()) or not r[1].rstrip():raise ValueError('Malformed four-line FASTQ at pair '+str(n+1))
  if name(h1)!=name(h2):raise ValueError('Mate names differ')
  n+=1;nb=len(x[1].rstrip())+len(y[1].rstrip());bases+=nb
  score=int.from_bytes(hashlib.sha256(b'20261202_plant_annotation:'+name(h1)).digest()[:8],'big')
  if score<threshold:
   rx=b''.join(x);ry=b''.join(y);g1.write(rx);g2.write(ry);stream_hash[0].update(rx);stream_hash[1].update(ry);kept+=1;selected_bases+=nb
if n!=a.full_pairs:raise ValueError('Observed full pair count differs from declared metadata')
def digest(path):
 h=hashlib.sha256()
 with path.open('rb') as f:
  for b in iter(lambda:f.read(8388608),b''):h.update(b)
 return h.hexdigest()
record={'status':'ready','full_pairs':n,'full_bases':bases,'expected_pairs':a.expected_pairs,'selected_pairs':kept,'selected_bases':selected_bases,'seed':'20261202_plant_annotation:','mates_preserved':True,'sequence_quality_order_preserved':True,'gzip_sha256':[digest(f) for f in out],'uncompressed_stream_sha256':[h.hexdigest() for h in stream_hash],'python':sys.version,'zlib':zlib.ZLIB_VERSION}
Path(str(a.output_prefix)+'.json').write_text(json.dumps(record,indent=2));print(json.dumps(record))
