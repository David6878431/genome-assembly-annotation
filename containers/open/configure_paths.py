from pathlib import Path
import os

share = Path('/opt/conda/share')
for directory in share.glob('evidencemodeler*/EvmUtils'):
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
