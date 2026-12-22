cd /tmp/claude-0/s/518830892029/scratchpad/r1
while pgrep -f "sr.py general up 1080" >/dev/null; do sleep 2; done
python3 -I mat4.py m_lite 2 matte $(seq 80 1 203) > logs/m1.txt 2>&1
