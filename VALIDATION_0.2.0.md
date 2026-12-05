# Validation of the 0.2.0 naming migration

Validated on Linux with Python 3.11.9 on 2026-12-05:

- 18 Python unit tests passed, with no skips.
- The existing Bash smoke suite passed all 12 checks, including configuration handling, stage argument boundaries and Docker mount construction. Scientific executables in that suite are test doubles.
- A fresh virtual environment installed the wheel offline with --no-index --no-deps.
- The installed command printed `genome-assembly-annotation 0.2.0`.
- Running `genome-assembly-annotation init` created `genome-assembly-annotation.toml`; default validation and a HiFi dry run used the new configuration environment variable and container paths.
- The installed module `genome_assembly_annotation`, bundled Skill launcher, tiny FASTA/GFF and paired FASTQ inspection succeeded.
- Python and workflow execution files inside the wheel matched the renamed source, and the wheel license matched the root MIT LICENSE.
- Skill frontmatter validation passed.

Reproduce the source checks in a Python 3.11+ Linux environment:

```bash
PYTHONPATH=src GENOME_ASSEMBLY_ANNOTATION_TEST_BASH=/bin/bash python -m unittest discover -s tests -p 'test_*.py' -v
bash tests/config_smoke.sh
python skills/genome-assembly-annotation/scripts/launch.py --version
```

These checks validate the new software entry points and packaging. They do not rerun the historical genomics experiments or establish biological accuracy. In the historical four-arm plant EVM regression, identical evidence and weights produced 2, 2, 4 and 5 changed CDS chains; the strict byte-identity criterion failed. That limitation is retained in the release notes. Private study inputs, genomes, reads and environments are not included in this repository.

