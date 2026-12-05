# Public open runtime images

These images are built independently from the pinned public micromamba base and conda-forge/Bioconda packages. They do not inherit any layer from the historical course images. No promotional startup banner, GeneMark program/key, private history or study database is copied into the build.

| Environment | Image | Included core tools |
| --- | --- | --- |
| Assembly | `ghcr.io/david6878431/genome-assembly-annotation-assembly:open-20261205` | Python 3.11, hifiasm 0.25.0, minimap2 2.31, SAMtools 1.21, SeqKit 2.14.0, assembly-stats 1.0.1, RagTag 2.1.0, BUSCO 6.1.0 |
| Structural annotation | `ghcr.io/david6878431/genome-assembly-annotation-annotation:open-20261205` | Python 3.11, Liftoff 1.6.3, GeMoMa 1.9, EVidenceModeler 2.1.0, RepeatMasker 4.1.9, RMBlast 2.14.1, gffread, ParaFly, SAMtools and minimap2 |

Target platform: **Linux amd64**. The workflow package remains 0.2.0; `open-20261205` identifies this separate runtime release. Exact image manifest digests and build revisions are recorded in `images.json` after publication. The prior `v0.2.0` code/Skill assets and historical scientific results remain frozen.

## Pull and enter

Public images can be pulled without a registry account:

```bash
docker pull ghcr.io/david6878431/genome-assembly-annotation-assembly:open-20261205
docker pull ghcr.io/david6878431/genome-assembly-annotation-annotation:open-20261205
mkdir -p analysis data database
docker run --rm -it --cpus 8 --memory 64g \
  --mount "type=bind,src=$PWD/analysis,dst=/work/analysis" \
  --mount "type=bind,src=$PWD/data,dst=/work/data,readonly" \
  --mount "type=bind,src=$PWD/database,dst=/work/database" \
  ghcr.io/david6878431/genome-assembly-annotation-assembly:open-20261205 bash
```

Use the annotation image in the last line to enter that environment. In Windows PowerShell use absolute host paths such as `D:/CodexData/GenomeAssemblyAnnotation/data` for the mount source. Running an image does not download scientific databases or start an analysis.

## Configure the host CLI

Install the workflow from the repository or its existing 0.2.0 wheel. Copy [`examples/open-runtime.toml`](../../examples/open-runtime.toml) to a new project directory as `genome-assembly-annotation.toml`, edit the read filename and host directories, then:

```bash
mkdir -p results data database
genome-assembly-annotation validate --config genome-assembly-annotation.toml --stage hifi --check-files
genome-assembly-annotation run hifi --config genome-assembly-annotation.toml --dry-run
genome-assembly-annotation run hifi --config genome-assembly-annotation.toml
# Review the assembly before evaluating it. The example selects stats only.
genome-assembly-annotation run assess --config genome-assembly-annotation.toml
```

The published 0.2.0 wheel's generated defaults still name the historical images. Set **both** `[docker].assembly_image` and `[docker].annotation_image` explicitly as in the new example. The recipe is an alternative runtime, not a retrospective rerun of the manuscript's frozen experiments.

For legacy shell entrypoints, explicitly set `ASSEMBLY_IMAGE` and `ANNOTATION_IMAGE` to the two public references before using `00.docker.sh`.

## Scope and external requirements

* HiFi assembly, basic statistics and BUSCO executables are provided. BUSCO needs a separately downloaded matching lineage under the configured database directory; the native smoke check tests its version, not a full BUSCO analysis.
* The annotation environment provides homology/structure tools and native EVM utilities. EVM requires real evidence and repeats prepared in the expected locations. Set `GEMOMA_JAR=/opt/gaa-tools/GeMoMa.jar` and, when applicable, `REPEATMASKER_DIR=/opt/gaa-tools/RepeatMasker`.
* Dfam, UniVec, BUSCO lineages, protein databases, raw reads and reference genomes must be acquired separately under their own terms. RepeatMasker cannot mask a genome without a configured appropriate library.
* **PASA/SeqClean/Trinity, BLAT/pBLAT, GeneMark, the historical course helper scripts, full Hi-C, gap filling and functional annotation dependencies are not bundled in these core images.** The existing PASA stage's default aligners and external helper paths cannot be assumed available. A complete RNA/PASA profile requires a separate documented installation and validation. The GeMoMa workflow stage also requires its separately documented conversion helper; the GeMoMa executable alone does not supply that helper.
* The workflow's 26 selectable entrypoints do not imply that these two core environments cover all 26. Do not silently switch an ongoing full legacy project to this environment.

## Verification, provenance and rebuilds

CI checks package metadata for missing license identifiers and excluded components/credential filenames, executes native FASTA indexing/statistics or GFF translation/validation micro-operations, and runs the package tests before pushing. This is installation/interface validation, not an independent biological benchmark or a legal opinion about every dependency. Third-party licenses remain applicable; the workflow's MIT license does not relicense the image's dependencies.

```bash
docker run --rm IMAGE python /opt/genome-assembly-annotation/containers/open/smoke.py assembly
# Use the annotation role with the annotation image.
docker run --rm IMAGE cat /usr/local/share/gaa/environment-manifest.json
docker run --rm IMAGE cat /usr/local/share/gaa/conda-linux-64.explicit.txt
```

`environment-manifest.json` records resolved package versions, builds, licenses, archive URLs and available checksums. Preserve each dependency's bundled license notices. Source recipes are maintained in [Bioconda](https://github.com/bioconda/bioconda-recipes) and [conda-forge](https://github.com/conda-forge); exact package archives are identified in the manifest. For reproduction, pull the digest in `images.json`; rebuilding the version-pinned YAML later can resolve different dependency builds. The explicit lock inside each published image identifies the actual package set used for that image.

```bash
docker build --build-arg PROFILE=assembly --build-arg REVISION="$(git rev-parse HEAD)" \
  -f containers/open/Dockerfile -t gaa-assembly:local .
docker build --build-arg PROFILE=annotation --build-arg REVISION="$(git rev-parse HEAD)" \
  -f containers/open/Dockerfile -t gaa-annotation:local .
```

Registry publishing uses the repository-scoped GitHub Actions token. No personal registry credential is included in the Dockerfile or image layers.
