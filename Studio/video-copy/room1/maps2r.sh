cd /tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1
sed -i 's/^    hide=//;' /dev/null
python3 -I maps2.py 0 166 s0.npz & python3 -I maps2.py 166 331 s1.npz & wait
