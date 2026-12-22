#!/bin/bash
# run.sh script.py args : runs a script of this folder with Python's safe mode (nothing else is loaded from the folder)
cd "$(dirname "$0")"; exec python3 -I -c "import sys;sys.path.insert(0,'.');f=sys.argv[1];sys.argv=sys.argv[1:];exec(compile(open(f).read(),f,'exec'),{'__name__':'__main__'})" "$@"
