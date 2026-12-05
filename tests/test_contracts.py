
import unittest,tempfile,gzip,json
from pathlib import Path
from genome_assembly_annotation.contracts import inspect,seal,verify
class ContractsTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
 def write(self,n,s):
  p=self.root/n;p.write_text(s);return p
 def test_compressed_multiline_fasta_and_multipart_shared_CDS_ID(self):
  f=self.root/'genome.fa.gz';f.write_bytes(gzip.compress(b'>chr1\nATGAAA\nAAATAA\n'))
  g=self.write('genes.gff3','##gff-version 3\nchr1\tx\tgene\t1\t12\t.\t+\t.\tID=g\nchr1\tx\tmRNA\t1\t12\t.\t+\t.\tID=t;Parent=g\nchr1\tx\tCDS\t1\t3\t.\t+\t0\tID=c;Parent=t\nchr1\tx\tCDS\t7\t12\t.\t+\t0\tID=c;Parent=t\n')
  self.assertEqual(inspect(fasta_path=f,gff_path=g)['status'],'passed')
 def test_pair_names_normalized_but_actual_mismatch_rejected(self):
  a=self.write('a.fq','@m/1 extra\nACGN\n+\n!I@+\n');b=self.write('b.fq','@m/2 extra\nACGN\n+\n!I@+\n')
  self.assertEqual(inspect(fastq_paths=[a,b])['status'],'passed')
  b.write_text(b.read_text().replace('@m/2','@n/2'))
  self.assertEqual(inspect(fastq_paths=[a,b])['checks'][0]['issue_counts']['mate_name_mismatch'],1)
 def test_same_size_tamper_and_manifest_exclusive_creation(self):
  f=self.write('genome.fa','>x\nATG\n');m=self.root/'manifest.json';seal(self.root,['genome.fa'],m)
  with self.assertRaises(FileExistsError):seal(self.root,['genome.fa'],m)
  f.write_text('>x\nACG\n');r=verify(self.root,m)
  self.assertIn('artifact_hash_mismatch',r['issue_counts']);self.assertNotIn('artifact_size_mismatch',r['issue_counts'])
 def test_manifest_cannot_escape_declared_root(self):
  m=self.write('unsafe.json',json.dumps({'schema':'genome_assembly_annotation.artifacts/1','files':[{'path':'../outside','bytes':0,'sha256':'0'*64}]}))
  with self.assertRaises(ValueError):verify(self.root,m)
 def test_truncated_gzip_is_failure_instead_of_successful_partial_parse(self):
  p=self.root/'x.fq.gz';p.write_bytes(gzip.compress(b'@a\nATG\n+\nIII\n')[:-8])
  self.assertEqual(inspect(fastq_paths=[p])['status'],'failed')
if __name__=='__main__':unittest.main()
