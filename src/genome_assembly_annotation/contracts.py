
"""Streaming input and artifact checks; these are not biological accuracy tests."""
from pathlib import Path
from collections import Counter
import gzip,hashlib,json,itertools,os,tempfile
from urllib.parse import unquote
DNA=set("ACGTRYSWKMBDHVNUacgtryswkmbdhvnu-.")
def digest(path):
 h=hashlib.sha256()
 with Path(path).open("rb") as f:
  for b in iter(lambda:f.read(8388608),b""):h.update(b)
 return h.hexdigest()
class Check:
 def __init__(self):self.issues=[];self.counts=Counter()
 def issue(self,code,detail):
  self.counts[code]+=1
  if len(self.issues)<100:self.issues.append({"code":code,"detail":str(detail)})
 def result(self,**facts):
  return {"status":"failed" if self.counts else "passed","issue_counts":dict(self.counts),"examples":self.issues,**facts}
def text_input(path):
 p=Path(path)
 with p.open("rb") as f:magic=f.read(2)
 return gzip.open(p,"rt",encoding="utf-8") if magic==b"\x1f\x8b" else p.open("rt",encoding="utf-8")
def fasta(path):
 c=Check();lengths={};name=None;n=0
 try:
  with text_input(path) as f:
   for line_no,line in enumerate(f,1):
    line=line.strip()
    if not line or line.startswith(";"):continue
    if line.startswith(">"):
     if name is not None:
      if n==0:c.issue("empty_sequence",name)
      lengths[name]=n
     name=line[1:].split()[0] if line[1:].split() else ""
     if not name:c.issue("empty_identifier",line_no)
     if name in lengths:c.issue("duplicate_identifier",name)
     n=0
    else:
     if name is None:c.issue("sequence_without_header",line_no);continue
     if set(line)-DNA:c.issue("invalid_DNA_characters",line_no)
     n+=len(line)
   if name is not None:
    if n==0:c.issue("empty_sequence",name)
    lengths[name]=n
  if not lengths:c.issue("no_sequences",path)
 except (OSError,EOFError,UnicodeError) as e:c.issue("unreadable_or_truncated",e)
 return c.result(path=str(path),format="FASTA",sequences=len(lengths),bases=sum(lengths.values()),lengths=lengths)
def fq_name(header):
 v=header[1:].split()[0] if header.startswith("@") and header[1:].split() else ""
 return v[:-2] if v.endswith(("/1","/2")) else v
def fastq_records(path,c):
 with text_input(path) as f:
  number=0
  while True:
   h=f.readline()
   if not h:break
   number+=1;seq=f.readline();plus=f.readline();qual=f.readline()
   if not seq or not plus or not qual:c.issue("truncated_FASTQ_record",number);break
   h=h.rstrip("\r\n");seq=seq.rstrip("\r\n");plus=plus.rstrip("\r\n");qual=qual.rstrip("\r\n")
   if not h.startswith("@") or not fq_name(h):c.issue("invalid_FASTQ_header",number)
   if not plus.startswith("+"):c.issue("invalid_FASTQ_separator",number)
   if not seq or len(seq)!=len(qual):c.issue("FASTQ_sequence_quality_length",number)
   if set(seq)-DNA:c.issue("invalid_DNA_characters",number)
   if any(ord(v)<33 or ord(v)>126 for v in qual):c.issue("invalid_FASTQ_quality",number)
   yield fq_name(h),len(seq)
def fastq(paths):
 c=Check();counts=[0]*len(paths);bases=[0]*len(paths)
 try:
  iters=[fastq_records(p,c) for p in paths]
  for values in itertools.zip_longest(*iters):
   for i,x in enumerate(values):
    if x is not None:counts[i]+=1;bases[i]+=x[1]
   if len(values)==2:
    if None in values:c.issue("mate_record_count_mismatch",counts)
    elif values[0][0]!=values[1][0]:c.issue("mate_name_mismatch",counts[0])
 except (OSError,EOFError,UnicodeError) as e:c.issue("unreadable_or_truncated",e)
 if not any(counts):c.issue("no_reads",paths)
 return c.result(paths=[str(p) for p in paths],format="four-line FASTQ",reads=counts,bases=bases)
def gff(path,lengths):
 c=Check();features={};rows=[];types=Counter()
 try:
  with text_input(path) as f:
   for n,line in enumerate(f,1):
    if line.startswith("##FASTA"):break
    if not line.strip() or line.startswith("#"):continue
    v=line.rstrip("\r\n").split("\t")
    if len(v)!=9:c.issue("GFF_columns",n);continue
    try:lo,hi=int(v[3]),int(v[4])
    except ValueError:c.issue("GFF_coordinate",n);continue
    if v[0] not in lengths:c.issue("GFF_unknown_sequence",v[0])
    elif not 1<=lo<=hi<=lengths[v[0]]:c.issue("GFF_out_of_bounds",n)
    if v[6] not in ["+","-",".","?"]:c.issue("GFF_strand",n)
    if v[2]=="CDS" and v[7] not in ["0","1","2"]:c.issue("GFF_CDS_phase",n)
    a=dict(x.split("=",1) for x in v[8].split(";") if "=" in x)
    ids=unquote(a.get("ID",""));parents=[unquote(x) for x in a.get("Parent","").split(",") if x]
    row=(v[0],lo,hi,v[6],v[2],parents);rows.append((n,row))
    if ids:
     if ids in features and v[2] in ["gene","mRNA","transcript"]:c.issue("GFF_duplicate_model_ID",ids)
     features.setdefault(ids,row)
    types[v[2]]+=1
  if not rows:c.issue("GFF_no_features",path)
  for n,row in rows:
   chrom,lo,hi,strand,kind,parents=row
   if kind in ["mRNA","transcript","CDS","exon"] and not parents:c.issue("GFF_missing_Parent_attribute",n)
   for parent in parents:
    if parent not in features:c.issue("GFF_missing_Parent_ID",parent);continue
    pc,pl,ph,ps,pk,pp=features[parent]
    if chrom!=pc or lo<pl or hi>ph:c.issue("GFF_parent_containment",n)
    if strand in ["+","-"] and ps in ["+","-"] and strand!=ps:c.issue("GFF_parent_strand",n)
 except (OSError,EOFError,UnicodeError) as e:c.issue("unreadable_or_truncated",e)
 return c.result(path=str(path),format="GFF3",feature_counts=dict(types))
def inspect(fasta_path=None,fastq_paths=None,gff_path=None):
 checks=[]
 if fasta_path:
  f=fasta(fasta_path);lengths=f.pop("lengths");checks.append(f)
  if gff_path:checks.append(gff(gff_path,lengths))
 elif gff_path:raise ValueError("--gff requires --fasta for coordinate checks")
 if fastq_paths:checks.append(fastq(fastq_paths))
 if not checks:raise ValueError("Select --fasta, --fastq, or --gff with --fasta")
 return {"schema":"genome_assembly_annotation.input-check/1","status":"passed" if all(x["status"]=="passed" for x in checks) else "failed","checks":checks,"scope":"Structural input checks, not biological correctness. FASTQ must be unwrapped four-line records."}
def host_path(config,value,executor):
 if executor=="local":return config.local_path(value)
 p=Path(value)
 for host,target in config.host_mounts():
  try:return host/p.relative_to(target)
  except ValueError:pass
 raise ValueError("Input is outside configured host mounts: "+str(value))
def validate_selected(config,stages,executor):
 from .config import FILE_KEYS,unresolved
 checks=[];seen=set();skipped=[]
 dna_keys={"POLISH_INPUT","INPUT_CONTIGS","SCAFFOLD_CONTIGS","SCAFFOLD_FASTA","FINAL_ASSEMBLY","GAPFILL_ASSEMBLY","CONTAMINANT_FASTA","ORGANELLE_FASTA","RRNA45S_FASTA","REF_GENOME","TRUSTED_TRANSCRIPTS"}
 for s in stages:
  required=list(s.required)
  if s.name=="assess":required+=["FINAL_ASSEMBLY"]
  seq_paths={}
  for key in required:
   if key not in FILE_KEYS or unresolved(config.pipeline.get(key)):continue
   p=host_path(config,str(config.pipeline[key]),executor)
   if key=="REF_GFF":continue
   if key not in dna_keys|{"HIFI_READS","ONT_READS"} and not key.endswith(("_R1","_R2")):
    skipped.append({"stage":s.name,"key":key,"path":str(p),"reason":"No supported DNA/FASTQ content check for this file type"});continue
   if key.endswith(("_R1","_R2")):seq_paths[key]=p;continue
   if p in seen:continue
   if key=="REF_GFF":continue
   seen.add(p)
   if key in {"HIFI_READS","ONT_READS"}:
    try:
     with text_input(p) as f:first=f.read(1)
     r=fastq([p]) if first=="@" else fasta(p)
    except (OSError,EOFError,UnicodeError) as e:r={"status":"failed","path":str(p),"error":str(e)}
   else:r=fasta(p)
   r.pop("lengths",None);checks.append(r)
  for key,p in list(seq_paths.items()):
   if not key.endswith("_R1"):continue
   pair=key[:-1]+"2";ps=[p,seq_paths[pair]] if pair in seq_paths else [p]
   if tuple(ps) not in seen:checks.append(fastq(ps));seen.add(tuple(ps))
  if s.name=="liftoff":
   fp=host_path(config,str(config.pipeline["REF_GENOME"]),executor)
   gp=host_path(config,str(config.pipeline["REF_GFF"]),executor)
   f=fasta(fp);checks.append(gff(gp,f["lengths"]))
 return {"schema":"genome_assembly_annotation.input-check/1","status":("not_applicable" if not checks else "passed" if all(r["status"]=="passed" for r in checks) else "failed"),"checks":checks,"skipped_inputs":skipped,"scope":"Declared selected DNA/FASTQ inputs and paired reference GFF only; unsupported file types and implicit legacy dependencies are not certified."}
def seal(root,paths,output):
 root=Path(root).resolve();files=[]
 for item in paths:
  p=Path(item);p=(root/p).resolve() if not p.is_absolute() else p.resolve()
  relative=p.relative_to(root).as_posix()
  if not p.is_file():raise ValueError("Artifact is not a regular file: "+str(p))
  files.append({"path":relative,"bytes":p.stat().st_size,"sha256":digest(p)})
 if len({x["path"] for x in files})!=len(files):raise ValueError("Repeated artifact")
 data={"schema":"genome_assembly_annotation.artifacts/1","files":files,"scope":"Byte identity, not biological correctness or automatic recovery."}
 output=Path(output)
 with output.open("x",encoding="utf-8") as f:json.dump(data,f,indent=2)
 return data
def verify(root,manifest):
 root=Path(root).resolve();data=json.loads(Path(manifest).read_text());c=Check()
 if data.get("schema")!="genome_assembly_annotation.artifacts/1":raise ValueError("Unsupported manifest schema")
 seen=set()
 for row in data["files"]:
  relative=Path(row["path"])
  if relative.is_absolute() or ".." in relative.parts:raise ValueError("Unsafe manifest path")
  p=(root/relative).resolve();p.relative_to(root)
  if row["path"] in seen:raise ValueError("Repeated manifest path")
  seen.add(row["path"])
  if not p.is_file():c.issue("artifact_missing",row["path"]);continue
  if p.stat().st_size!=row["bytes"]:c.issue("artifact_size_mismatch",row["path"])
  if digest(p)!=row["sha256"]:c.issue("artifact_hash_mismatch",row["path"])
 if not seen:c.issue("empty_manifest",manifest)
 return c.result(schema="genome_assembly_annotation.artifact-verification/1",artifacts=len(seen))
