#!/bin/bash
# runs one of my python scripts from this folder
cd "$(dirname "$0")" && python3 -I -c "import sys,runpy;sys.path.insert(0,'$PWD');runpy.run_path('$PWD/$1',run_name='__main__')"
