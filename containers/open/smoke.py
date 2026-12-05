"""Native-tool smoke checks. These are not full biological benchmarks."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

role = sys.argv[1]
def run(argv, expected=(0,)):
    r = subprocess.run(argv, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
    assert r.returncode in expected, (argv, r.returncode, r.stdout[-2000:], r.stderr[-2000:])
    return r

run(['genome-assembly-annotation', '--version'])
required = ['python', 'samtools', 'minimap2', 'seqkit']
required += ['hifiasm', 'assembly-stats', 'ragtag.py', 'busco'] if role == 'assembly' else ['liftoff', 'gffread', 'java', 'ParaFly', 'RepeatMasker', 'gff3_gene_prediction_file_validator.pl']
for name in required:
    assert shutil.which(name), name
with tempfile.TemporaryDirectory() as d:
    d = Path(d)
    fasta = d/'genome.fa'
    fasta.write_text('>chr1\nATGAAATAA\n')
    run(['samtools', 'faidx', str(fasta)])
    assert (d/'genome.fa.fai').read_text().startswith('chr1\t9\t')
    run(['seqkit', 'stats', str(fasta)])
    if role == 'assembly':
        assert run(['hifiasm', '--version']).stdout.strip()
        run(['assembly-stats', str(fasta)])
        run(['busco', '--version'])
    else:
        gff = d/'genes.gff3'
        gff.write_text('##gff-version 3\nchr1\ttest\tgene\t1\t9\t.\t+\t.\tID=g1\nchr1\ttest\tmRNA\t1\t9\t.\t+\t.\tID=t1;Parent=g1\nchr1\ttest\texon\t1\t9\t.\t+\t.\tID=e1;Parent=t1\nchr1\ttest\tCDS\t1\t9\t.\t+\t0\tID=c1;Parent=t1\n')
        protein = d/'protein.fa'
        run(['gffread', str(gff), '-g', str(fasta), '-y', str(protein)])
        assert protein.stat().st_size > 0
        run(['gff3_gene_prediction_file_validator.pl', str(gff)])
        run(['liftoff', '-h'])
        assert Path('/opt/gaa-tools/GeMoMa.jar').is_file()
metadata = json.loads(Path('/usr/local/share/gaa/environment-manifest.json').read_text())
assert metadata['packages']
print(json.dumps({'status': 'passed', 'role': role, 'native_tools': required,
                  'scope': 'Installation, native micro-operations and entrypoints; no full biological rerun'}))
