#!/usr/bin/env python3
"""Count YAML source files or nonblank, non-comment source lines.
No traversal of symlinked directories or files. Exit nonzero on read errors."""
import argparse
import os
from pathlib import Path

EXCLUDED = {'custom_components','.git','.storage','deps','www','__pycache__'}

def counts(root, lines):
    files=total=0
    def fail(error):
        raise error
    for directory, dirs, names in os.walk(root,onerror=fail,followlinks=False):
        dirs[:]=[d for d in dirs if d not in EXCLUDED and not Path(directory,d).is_symlink()]
        for name in names:
            path=Path(directory,name)
            if not name.endswith('.yaml') or path.is_symlink() or not path.is_file():
                continue
            files+=1
            if lines:
                with path.open(encoding='utf-8-sig') as source:
                    total+=sum(bool(line.strip()) and not line.lstrip().startswith('#') for line in source)
    return total if lines else files

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=['files','lines'])
    p.add_argument('--root',type=Path,default=Path('/config'))
    a=p.parse_args()
    if not a.root.is_dir():p.error('Root directory does not exist')
    print(counts(a.root,a.mode=='lines'))
