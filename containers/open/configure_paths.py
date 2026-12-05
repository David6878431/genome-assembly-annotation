from pathlib import Path
import os

share = Path('/opt/conda/share')
evm_directories = list(share.glob('evidencemodeler*/EvmUtils'))
evm_directories += list(Path('/opt/conda/opt').glob('evidencemodeler*/EvmUtils'))
evm_directories += [Path('/opt/conda/bin/EvmUtils')]
for directory in evm_directories:
    for script in directory.glob('*.pl'):
        link = Path('/usr/local/bin') / script.name
        if not link.exists():
            link.symlink_to(script)
for jar in share.glob('gemoma*/GeMoMa*.jar'):
    link = Path('/opt/gaa-tools/GeMoMa.jar')
    if not link.exists():
        link.symlink_to(jar)
for directory in share.glob('RepeatMasker*'):
    if (directory / 'RepeatMasker').is_file():
        link = Path('/opt/gaa-tools/RepeatMasker')
        if not link.exists():
            link.symlink_to(directory, target_is_directory=True)
