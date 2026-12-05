# Genome Assembly and Annotation  0.2.0
This release integrates the tested annotation interface fixes and adds explicit structural input checks, portable artifact manifests, and execution provenance. It organizes existing scientific tools; it does not introduce a new assembly or gene-prediction algorithm.

## Install and try the core without scientific dependencies
Requires Python 3.11 or later. Install the supplied frozen wheel in a fresh virtual environment:
```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install --no-index --no-deps genome_assembly_annotation-0.2.0-py3-none-any.whl
.venv/bin/python -m genome_assembly_annotation --version
.venv/bin/python -m genome_assembly_annotation inspect --fasta examples/minimal/genome.fa --gff examples/minimal/genes.gff3
.venv/bin/python -m genome_assembly_annotation inspect --fastq examples/minimal/R1.fastq examples/minimal/R2.fastq
```
The two inspection commands must return status=passed and exit 0. They check file structure, not biological accuracy. FASTQ inspection supports unwrapped, four-line records; reads and qualities are never changed.

## Selected-stage checks
`genome-assembly-annotation validate --config study.toml --executor local --stage pasa --check-files --deep` streams the selected configured read files.
For Liftoff, deep validation also checks reference GFF parent relationships and coordinates against its paired DNA.
Docker mode maps configured container paths back to host mounts for these selected checks. It does not inspect arbitrary image files or every implicit legacy dependency.
Deep checks are opt-in. Ordinary validate/run retains historical validation scope. A deep-check failure must be acted on before starting a scientific stage.
Deep-check results are JSON. Preliminary configuration or missing-file errors from the legacy configuration layer remain textual.

## Frozen artifact identity and relocation
```bash
.venv/bin/python -m genome_assembly_annotation seal --root examples/minimal --file genome.fa --file genes.gff3 --output minimal-manifest.json
.venv/bin/python -m genome_assembly_annotation verify --root examples/minimal --manifest minimal-manifest.json
```
Manifest creation is exclusive and will not overwrite an existing file. Paths are relative to the declared root, allowing byte-identical files to move together. Verification checks size and SHA-256, including same-size edits, and returns nonzero for mismatch. It does not establish biological correctness, recover jobs, or certify files outside the declared manifest.

## Genomics execution and tested annotation profile
Scientific tools, databases and suitable compute resources are separate dependencies. The historical annotation image used in these experiments was `omicsclass/genome-annotation:v1.0`, image ID `sha256:53ae097c96eb0b560b61660e008fbacb52dddf9083bff45f2c97587e1c972d3a`. An image ID alone is not a distributable image or proof of anonymous registry access.
The tested implementation ran the local executor inside that image, with a mounted Python 3.11 runtime and candidate virtual environment. Set PIPELINE_PYTHON to that mounted interpreter; the image's own default Python is not sufficient for this package. See the historical full study recipe and environment identity records in the private reproduction materials.
The annotation integration follows explicit prerequisites: RepeatMasker preprocessing, GeMoMa and Liftoff homology models, RNA/PASA coding models, then EVM. The 26 stage names are selectable interfaces, not an automatically resolved dependency graph.
This release integrates:
- NCBI UniVec legacy BLAST index preparation and an explicit nonempty SeqClean-output check.
- Mandatory PASA/TransDecoder coding-model export, separated from optional predictor-training filters.
- EVM coding-model interface normalization with source-prefixed identifiers, coding-segment exons, CDS bounds and explicit phase handling. Raw evidence and exclusion reasons are preserved.
- GeMoMa, Liftoff and RNA-derived coding models as OTHER_PREDICTION evidence. They are not relabelled as splice alignment evidence.
- Portable packaged conversion through `PIPELINE_PYTHON -m genome_assembly_annotation.annotation --workdir ...`.
The conversion is a scientific interface adaptation: it can exclude nonstandard slippage/overlapping models from EVM input, and it records exclusions. It does not delete raw models or genomic contigs.

Explicit parameters and defaults:
| Parameter | Default | Interpretation |
|---|---:|---|
| MAX_INTRON_LENGTH | 100000 | Trinity genome-guided and PASA maximum intron length |
| TRINITY_JACCARD_CLIP | 0 | Enable with 1 only when justified for the study |
| EVM_INCLUDE_RNA | 1 | Set 0 for an explicitly planned RNA-model omission arm |
| EVM_SEGMENT_SIZE | 100000 | EVM genomic partition size |
| EVM_OVERLAP_SIZE | 10000 | Must be smaller than segment size |
| EVM_MIN_INTRON | 20 | EVM minimum intron length |
| EVM_WEIGHT_GEMOMA / LIFTOFF / RNA | 7 / 8 / 10 | Study defaults; not universally optimal weights |
The prior yeast experiment used max intron 10000 and Jaccard clipping enabled; reproducing it requires those explicit settings. Plant results use the frozen plant profile. Nuclear code 1 does not validate organelle gene models.

## Provenance and limits
New run.json records identify the package version, original configuration SHA-256, effective shell configuration SHA-256, selected workflow script SHA-256 values and executed argv. They do not automatically hash every read, reference, external binary or output. Use explicit artifact manifests and recorded tool/database identities for those files.
No automatic checkpoint/resume feature is introduced. Existing intermediate files must not be treated as verified checkpoints solely because they exist.
Internal synthetic fault tests, technical repeats, biological samples and external-machine reproducibility must be reported separately. The extra scanning does additional work; short-file validation timings do not establish whole-pipeline speed improvements.
Project code is licensed under MIT as authorized by its rights holder. See THIRD_PARTY_NOTICES.md for external-resource boundaries. The source and software distribution are published in this GitHub repository. Private scientific study materials are separate and have no public DOI.

## Experimental lineage
Plant preprocessing and prespecified primary experiments were frozen under 0.2.0rc1. Version 0.2.0 tightens the type check for integer 0/1 switches and updates packaging/documentation; the scientific stage scripts, model normalizer, standalone inspect algorithms and native scientific settings remain unchanged. The selected-stage deep-check dispatcher is narrowed to explicitly supported file types. Both tested switches are integers in every scientific profile. Four plant EVM reruns completed with identical combined evidence and weights but 2, 2, 4 and 5 changed CDS chains among 25,851, 25,562, 25,655 and 25,402 transcripts. The prespecified byte-identity endpoint failed; this release does not claim deterministic native scientific outputs. Primary frozen biological results are retained, and the discrepancy mechanism has not been established. The namespace migration changes Python import/CLI identifiers, configuration defaults and recorded schema names; it does not constitute a new full biological rerun.

Deep scanning supports declared DNA FASTA/FASTQ inputs and paired Liftoff reference GFF. Protein libraries, executables and metadata files are explicitly reported as skipped. If no eligible sequence input is selected, status is not_applicable and validate --deep returns nonzero; this is not evidence that an unsupported input is corrupt. Use ordinary validation and the relevant scientific tools for unsupported file types.

## Unified naming in this GitHub publication
Package and command: `genome-assembly-annotation`. Python module: `genome_assembly_annotation`. Default configuration: `genome-assembly-annotation.toml`. Log root: `.genome-assembly-annotation`. Shell configuration environment variable: `GENOME_ASSEMBLY_ANNOTATION_CONFIG`. Update callers when upgrading; old configuration files can still be selected explicitly with --config. Real third-party container image references retain their upstream identifiers.
