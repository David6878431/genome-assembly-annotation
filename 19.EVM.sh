#!/usr/bin/env bash
set -Eeuo pipefail
source "$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)/env.sh"
mkdir -p "$workdir/19.EVM"
cd "$workdir/19.EVM"
ln -s ../14.Repeat/4.RepeatMasker/genome.fa.masked genome.softmasked.fa
evm_input_args=(--workdir "$workdir")
if [[ "${EVM_INCLUDE_RNA:-1}" == 0 ]]; then evm_input_args+=(--without-rna); fi
"$PIPELINE_PYTHON" -m genome_assembly_annotation.annotation "${evm_input_args[@]}"
gff3_gene_prediction_file_validator.pl combined.gff3
printf 'OTHER_PREDICTION\tLiftoff\t%s\nOTHER_PREDICTION\tGeMoMa\t%s\n' "$EVM_WEIGHT_LIFTOFF" "$EVM_WEIGHT_GEMOMA" > weights.txt
if [[ "$EVM_INCLUDE_RNA" == 1 ]]; then printf 'OTHER_PREDICTION\ttransdecoder\t%s\n' "$EVM_WEIGHT_RNA" >> weights.txt; fi
partition_EVM_inputs.pl --genome genome.softmasked.fa --gene_predictions combined.gff3 --repeats "$workdir/14.Repeat/genome.all.repeat.sorted.gff" --segmentSize "$EVM_SEGMENT_SIZE" --overlapSize "$EVM_OVERLAP_SIZE" --partition_listing partitions_list.out
write_EVM_commands.pl --genome genome.softmasked.fa --weights "$PWD/weights.txt" --gene_predictions combined.gff3 --repeats "$workdir/14.Repeat/genome.all.repeat.sorted.gff" --min_intron_length "$EVM_MIN_INTRON" --output_file_name evm.out --partitions "$PWD/partitions_list.out" > commands.sh
ParaFly -c commands.sh -CPU "$threads"
recombine_EVM_partial_outputs.pl --partitions partitions_list.out --min_intron_length "$EVM_MIN_INTRON" --output_file_name evm.out
convert_EVM_outputs_to_GFF3.pl --partitions partitions_list.out --output evm.out --genome genome.softmasked.fa
"$PIPELINE_PYTHON" -c 'from pathlib import Path; paths=sorted(Path(".").glob("*/evm.out.gff3")); assert paths; out=Path("evm.gff3"); out.write_text("##gff-version 3\n"+"".join(p.read_text() for p in paths)); assert out.stat().st_size>1000'
gffread evm.gff3 -g genome.softmasked.fa -y evm.proteins.faa -x evm.cds.fna -w evm.transcripts.fna
