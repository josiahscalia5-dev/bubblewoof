#!/bin/bash
# install.sh : what the enemy pictures need. Unpacks the finished 3D parts (stock enemy-3d: dials, wall of fluff, socks) and, with "blender", installs Blender (free) as a python module in bl/env.
B=/tmp/claude-0/s/518830892029/scratchpad/bl; mkdir -p $B; [ -s $B/layers.npz ] && python3 -I - <<'PY'
import sys;sys.path.insert(0,'/tmp/claude-0/s/518830892029/scratchpad/pylib')
import numpy as np
B='/tmp/claude-0/s/518830892029/scratchpad/bl/';z=np.load(B+'layers.npz')
for n in z.files:np.save(B+n+'.npy',z[n].astype(np.float32))
print('3D parts back:',*z.files)
PY
[ "$1" = blender ] && { [ -x $B/env/bin/python ] || python3 -m venv $B/env; $B/env/bin/pip install -q --disable-pip-version-check bpy scipy; $B/env/bin/python -I -c 'import bpy;print("Blender",bpy.app.version_string)'; }
exit 0
