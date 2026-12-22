# packall.sh : Room 1's pictures 12..330 (pics2.py), then the film for the phone (tunnel.new.mp4) and the test copy (quick.new.webm)
cd /tmp/claude-0/s/518830892029/scratchpad/r1; n=${WORK:-3}; date -u +%H:%M:%S
for k in $(seq 0 $((n-1))); do nice -n 6 python3 -I pics2.py $k $n > log_pics_$k.txt 2>&1 & done; wait; tail -qn1 log_pics_*.txt; date -u +%H:%M:%S; ls pics | wc -l
ROOM_VIDEO=/home/user/bubblewoof/Studio/originals/room1-rainbow-tunnel.mp4 nice -n 6 python3 -I pack.py stage/tunnel.new.mp4 12 331; ls -la stage/tunnel.new.mp4; date -u +%H:%M:%S; echo packall done
