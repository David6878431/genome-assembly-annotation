
import unittest,tempfile
from pathlib import Path
from genome_assembly_annotation.config import load_config
from genome_assembly_annotation.contracts import validate_selected
from genome_assembly_annotation.stages import get_stage
class SelectedFileTypeTests(unittest.TestCase):
 def test_protein_and_executable_inputs_are_not_misreported_as_corrupt_DNA(self):
  with tempfile.TemporaryDirectory() as temp:
   root=Path(temp);protein=root/'proteins.faa';protein.write_text('>p\nMKWVTFISLLFLFSSAYS\n')
   cfg=root/'config.toml';cfg.write_text('[pipeline]\nworkdir="/work/out"\ndatadir="/work/data"\ndatabase="/work/db"\nscriptsdir="/work/script"\nthreads=1\nUNIPROT_FASTA="'+protein.as_posix()+'"\nINTERPROSCAN="/bin/true"\nEGGNOG_TAX_SCOPE="Eukaryota"\n')
   result=validate_selected(load_config(cfg),[get_stage('function')],'local')
   self.assertEqual(result['status'],'not_applicable')
   self.assertEqual({x['key'] for x in result['skipped_inputs']},{'UNIPROT_FASTA','INTERPROSCAN'})
   self.assertEqual(result['checks'],[])
