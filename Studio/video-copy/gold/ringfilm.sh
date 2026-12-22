# ringfilm.sh : the strips round the laundry room's rings again (ringtop.npz), then the room's film with them (tube.ring3.mp4)
cd /tmp/claude-0/s/518830892029/scratchpad/gold; date -u +%H:%M:%S
SN=r2/stage/sn_gold PARTS=${PARTS:-2} nice -n 5 python3 -I ringtop.py prep 2>&1 | tail -3; date -u +%H:%M:%S
PARTS=${PARTS:-2} nice -n 5 python3 -I gold.py make $PWD/tube.ring3.mp4 2>&1 | tail -3; ls -la tube.ring3.mp4; date -u +%H:%M:%S; echo ringfilm done
