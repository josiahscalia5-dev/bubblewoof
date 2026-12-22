cd /tmp/claude-0/s/058206007938/scratchpad/bw/bw/r1
python3 -I ext.py $(seq 0 1 180) > logs/e0.txt 2>&1 &
python3 -I ext.py $(seq 181 1 360) > logs/e1.txt 2>&1 &
wait; echo finished > logs/e2.txt
