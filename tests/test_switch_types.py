import unittest,tempfile
from pathlib import Path
from genome_assembly_annotation.config import load_config,ConfigError
class SwitchTypeRegression(unittest.TestCase):
 def test_float_switch_does_not_silently_change_requested_ablation(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"case.toml"
   base='[pipeline]\nworkdir="/work/out"\ndatadir="/work/data"\ndatabase="/work/database"\nscriptsdir="/work/script"\nthreads=1\n'
   for switch in ["EVM_INCLUDE_RNA","TRINITY_JACCARD_CLIP"]:
    for invalid in ["0.0","1.0",'"0"']:
     p.write_text(base+switch+"="+invalid+"\n")
     with self.assertRaises(ConfigError):load_config(p).validate([],"local")
    for valid in [0,1]:
     p.write_text(base+switch+"="+str(valid)+"\n");load_config(p).validate([],"local")
