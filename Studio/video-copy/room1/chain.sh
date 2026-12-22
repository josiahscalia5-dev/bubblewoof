cd /tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1
while pgrep -f "mat4.py m_lite 2 matte" >/dev/null; do sleep 2; done
python3 -I pose2.py 0 180 q0.npy & python3 -I pose2.py 180 361 q1.npy & wait
python3 -I redo.py re0 q0.npy,q1.npy > todo0.txt
python3 -I mat4p.py m_lite 2 matte_r $(cat todo0.txt)
echo finished
