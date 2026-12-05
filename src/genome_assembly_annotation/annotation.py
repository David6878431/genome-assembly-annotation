from pathlib import Path
import collections,json,hashlib,tempfile
def prepare(source,raw,dest,metadata):
 rows=[];trans={};genes={};cds=collections.defaultdict(list);exons=collections.defaultdict(list)
 def attrs(f):return dict(x.split('=',1) for x in f[8].split(';') if '=' in x)
 for line in Path(raw).read_text().splitlines():
  if not line.strip() or line.startswith('#'):continue
  f=line.split('\t');assert len(f)==9;rows.append(f);a=attrs(f)
  if f[2]=='gene':genes[a['ID']]=f
  elif f[2] in ['mRNA','transcript']:trans[a['ID']]=f
  elif f[2] in ['CDS','exon']:
   for parent in a['Parent'].split(','):(cds if f[2]=='CDS' else exons)[parent].append(f)
 rejected={};kept={};phase_filled=0
 for tid,t in trans.items():
  parts=cds[tid];reasons=[]
  if not parts:reasons.append('no_CDS')
  if any('ribosomal slippage' in f[8].lower() or 'ribosomal%20slippage' in f[8].lower() for f in parts):reasons.append('programmed_ribosomal_slippage')
  for exon in exons[tid]:
   if sum(int(exon[3])<=int(f[3]) and int(f[4])<=int(exon[4]) for f in parts)>1:reasons.append('multiple_CDS_segments_within_one_exon')
  parts=sorted(parts,key=lambda f:int(f[3]),reverse=t[6]=='-')
  genomic=sorted(parts,key=lambda f:int(f[3]))
  if any(int(b[3])<=int(a[4]) for a,b in zip(genomic,genomic[1:])):reasons.append('overlapping_CDS_segments')
  if reasons:rejected[tid]=sorted(set(reasons));continue
  assert all(f[0]==t[0] and f[6]==t[6] for f in parts)
  initial=int(parts[0][7]) if parts[0][7] in ['0','1','2'] else 0;length=0
  new=[]
  for j,f in enumerate(parts):
   f=f.copy();expected=initial if j==0 else (3-(length-initial)%3)%3
   if f[7] not in ['0','1','2']:f[7]=str(expected);phase_filled+=1
   else:assert int(f[7])==expected,(source,tid,'inconsistent provided CDS phase')
   length+=int(f[4])-int(f[3])+1;new.append(f)
  kept[tid]=new
 by_gene=collections.defaultdict(list)
 for tid in kept:
  a=attrs(trans[tid]);assert len(a['Parent'].split(','))==1;by_gene[a['Parent']].append(tid)
 output=['##gff-version 3']
 for gid,tids in by_gene.items():
  g=genes[gid].copy();allparts=[f for t in tids for f in kept[t]];g[3]=str(min(int(f[3]) for f in allparts));g[4]=str(max(int(f[4]) for f in allparts));output.append('\t'.join(g))
  for tid in tids:
   parts=kept[tid];t=trans[tid].copy();t[2]='mRNA';t[3]=str(min(int(f[3]) for f in parts));t[4]=str(max(int(f[4]) for f in parts));output.append('\t'.join(t))
   for j,f in enumerate(parts,1):
    e=f.copy();e[2]='exon';e[7]='.';e[8]='ID='+tid+'.coding_exon'+str(j)+';Parent='+tid;output.append('\t'.join(e))
    f=f.copy();f[8]='ID='+tid+'.coding_CDS'+str(j)+';Parent='+tid;output.append('\t'.join(f))
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True);metadata=Path(metadata);metadata.mkdir(parents=True,exist_ok=True);target=dest/(source+'.coding.gff3');handle=tempfile.NamedTemporaryFile(mode='w',dir=str(dest),prefix=source+'.',suffix='.tmp',delete=False);handle.write('\n'.join(output)+'\n');handle.close();Path(handle.name).replace(target);target.chmod(0o644)
 receipt={'source':source,'raw_file':str(raw),'raw_sha256':hashlib.sha256(Path(raw).read_bytes()).hexdigest(),'prepared_file':str(target),'prepared_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'input_genes':len(genes),'input_transcripts':len(trans),'retained_genes':len(by_gene),'retained_transcripts':len(kept),'excluded_transcripts':rejected,'CDS_phase_filled':phase_filled,'scope':'coding model interface normalization; exons equal coding segments; gene/transcript bounds trimmed to CDS; special slippage models excluded only from EVM input; all raw evidence retained','initial_phase_rule':'preserve numeric first phase, otherwise 0; later phases derived from spliced coding lengths'}
 (metadata/('prepared_'+source+'.json')).write_text(json.dumps(receipt,indent=2));return target

from pathlib import Path
import json,collections,argparse
parser=argparse.ArgumentParser();parser.add_argument('--workdir',type=Path,required=True);parser.add_argument('--without-rna',action='store_true');args=parser.parse_args();W=args.workdir;dest=W/'19.EVM';dest.mkdir(parents=True,exist_ok=True);counts={}
inputs=[('GeMoMa',W/'16.GeMoMa/gemoma.evm.format.gff3'),('Liftoff',W/'17.liftoff/liftoff.gene.gff3')]
if not args.without_rna:inputs.append(('transdecoder',W/'18.PASA/pasa.sqlite.assemblies.fasta.transdecoder.genome.gff3'))
out=['##gff-version 3']
for source,path in inputs:
 path=prepare(source,path,dest/'prepared_evidence',dest/'normalization_metadata')
 counts[source]=collections.Counter()
 for line in path.read_text().splitlines():
  if line.startswith('#') or not line.strip():continue
  f=line.split('\t');assert len(f)==9,(path,line)
  if f[2] not in ['gene','mRNA','transcript','CDS','exon']:continue
  if f[2]=='transcript':f[2]='mRNA'
  a=[]
  for attr in f[8].split(';'):
   if '=' not in attr:continue
   key,val=attr.split('=',1)
   if key in ['ID','Parent','Derives_from']:val=','.join(source+'__'+v for v in val.split(','))
   a.append(key+'='+val)
  f[1]=source;f[8]=';'.join(a);out.append('\t'.join(f));counts[source][f[2]]+=1
 assert counts[source]['CDS']>0,counts[source]
(dest/'combined.gff3').write_text('\n'.join(out)+'\n')
(dest/'evidence_sources.json').write_text(json.dumps(counts,indent=2))
