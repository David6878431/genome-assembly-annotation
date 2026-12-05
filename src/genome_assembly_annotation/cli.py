import argparse
import json
from pathlib import Path
import sys

from . import __version__
from .config import ConfigError, example_toml, load_config
from .runner import StageFailure, preview, run_stages
from .stages import STAGES, get_stage


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(
        prog="genome-assembly-annotation", description="Genome Assembly and Annotation: run selected assembly, evaluation and annotation stages.")
    root.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = root.add_subparsers(dest="command", required=True)
    init = sub.add_parser("init", help="Write a TOML configuration template.")
    init.add_argument("path", nargs="?", default="genome-assembly-annotation.toml")
    sub.add_parser("stages", help="List supported workflow stages.")
    validate = sub.add_parser("validate", help="Check config and selected stage parameters.")
    validate.add_argument("--config", "-c", default="genome-assembly-annotation.toml")
    validate.add_argument("--stage", action="append", default=[])
    validate.add_argument("--executor", choices=("docker", "local"), default="docker")
    validate.add_argument("--check-files", action="store_true",
                          help="Check host directories (Docker) or selected input files (local).")
    run = sub.add_parser("run", help="Run explicitly selected stages in the given order.")
    run.add_argument("stages", nargs="+", help="Names from 'genome-assembly-annotation stages'.")
    run.add_argument("--config", "-c", default="genome-assembly-annotation.toml")
    run.add_argument("--executor", choices=("docker", "local"), default="docker")
    run.add_argument("--bash", default="bash", help="Bash executable for local execution.")
    run.add_argument("--log-dir", help="Parent directory for execution logs.")
    run.add_argument("--dry-run", action="store_true", help="Print argv only; no analysis or Docker calls.")
    validate.add_argument("--deep", action="store_true", help="Stream selected sequence inputs and check reference GFF structure.")
    inspect_cmd = sub.add_parser("inspect", help="Check DNA FASTA, unwrapped FASTQ pairs, or GFF coordinates as JSON.")
    inspect_cmd.add_argument("--fasta")
    inspect_cmd.add_argument("--fastq", nargs="+")
    inspect_cmd.add_argument("--gff")
    seal_cmd = sub.add_parser("seal", help="Create an exclusive, portable SHA-256 artifact manifest.")
    seal_cmd.add_argument("--root", required=True)
    seal_cmd.add_argument("--file", action="append", required=True)
    seal_cmd.add_argument("--output", required=True)
    verify_cmd = sub.add_parser("verify", help="Verify artifact bytes; does not resume computations.")
    verify_cmd.add_argument("--root", required=True)
    verify_cmd.add_argument("--manifest", required=True)
    return root


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        if args.command in {"inspect", "seal", "verify"}:
            from . import contracts
            if args.command == "inspect":
                if args.fastq and len(args.fastq) not in [1, 2]:
                    raise ValueError("--fastq takes one file or two mate files")
                result = contracts.inspect(args.fasta, args.fastq, args.gff)
            elif args.command == "seal":
                result = contracts.seal(args.root, args.file, args.output)
            else:
                result = contracts.verify(args.root, args.manifest)
            print(json.dumps(result, indent=2, ensure_ascii=False))
            return 2 if result.get("status") == "failed" else 0
        elif args.command == "init":
            target = Path(args.path).expanduser().resolve()
            content = example_toml()
            target.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation protects an existing sample configuration.
            with target.open("x", encoding="utf-8", newline="\n") as output:
                output.write(content)
            print(f"Created {target}; replace sample parameters before running.")
        elif args.command == "stages":
            for stage in STAGES:
                print(f"{stage.name:15} {stage.image:10} {stage.description}")
        elif args.command == "validate":
            config = load_config(args.config)
            config.validate([get_stage(name) for name in args.stage],
                            args.executor, args.check_files or args.deep)
            if args.deep:
                from .contracts import validate_selected
                result = validate_selected(config, [get_stage(name) for name in args.stage], args.executor)
                print(json.dumps(result, indent=2, ensure_ascii=False))
                return 0 if result["status"] == "passed" else 2
            print("Configuration valid for the selected checks.")
            if not args.stage:
                print("No stage selected: biological placeholders for unused stages were not checked.")
            print("This does not verify software versions, databases, or biological results.")
        else:
            config = load_config(args.config)
            stages = [get_stage(name) for name in args.stages]
            names = [stage.name for stage in stages]
            if len(set(names)) != len(names):
                raise ConfigError("Do not repeat a stage in one invocation.")
            if "hic-prepare" in names and "hic-finalize" in names:
                raise ConfigError("Separate Hi-C prepare/finalize invocations are required for manual review.")
            if args.dry_run:
                print(json.dumps(preview(config, stages, args.executor, args.bash),
                                 indent=2, ensure_ascii=False))
                print("Dry run only; <generated-config.sh> is a placeholder.", file=sys.stderr)
            else:
                logs = run_stages(config, stages, args.executor, args.bash, args.log_dir)
                print(f"Finished. Run report: {logs / 'run.json'}")
        return 0
    except KeyboardInterrupt:
        print("Interrupted.", file=sys.stderr)
        return 130
    except StageFailure as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return error.returncode if 0 < error.returncode < 126 else 1
    except (ConfigError, OSError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
