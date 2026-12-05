
"""Run the core demonstration after installing the supplied wheel."""
from pathlib import Path
import subprocess,sys,tempfile
root=Path(__file__).resolve().parent
def run(*args):subprocess.run([sys.executable,'-m','genome_assembly_annotation',*map(str,args)],check=True)
run('inspect','--fasta',root/'genome.fa','--gff',root/'genes.gff3')
run('inspect','--fastq',root/'R1.fastq',root/'R2.fastq')
with tempfile.TemporaryDirectory() as d:
 manifest=Path(d)/'artifacts.json'
 run('seal','--root',root,'--file','genome.fa','--file','genes.gff3','--output',manifest)
 run('verify','--root',root,'--manifest',manifest)
print('Core example passed; no scientific assembly or annotation tools were invoked.')
