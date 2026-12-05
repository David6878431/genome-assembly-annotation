
"""Create task-scoped compatibility launchers; never change global PATH."""
from pathlib import Path
import argparse,shlex,shutil
p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--liftoff',type=Path);p.add_argument('--python',type=Path);args=p.parse_args()
args.output.mkdir(parents=True,exist_ok=True)
for name,target in [('liftoff',args.liftoff),('python',args.python)]:
 if target is None:continue
 target=target.expanduser().resolve()
 if not target.is_file():p.error('Executable not found: '+str(target))
 out=args.output/name
 with out.open('x') as f:f.write('#!/bin/bash\nexec '+shlex.quote(str(target))+' "$@"\n')
 out.chmod(0o755)
print(args.output)
