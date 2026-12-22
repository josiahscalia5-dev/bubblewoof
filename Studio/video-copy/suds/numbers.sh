# numbers.sh : Suds' encounters (ways.py) into the two room files of the game and into the test copies
cd /tmp/claude-0/s/518830892029/scratchpad/suds && python3 -I ways.py | cut -c1-150 && G=/home/user/bubblewoof/Game/web/art
cd ../r1 && python3 -I pack.py $G/tunnel.mp4 12 331 numbers && python3 -I pack.py stage/tunnel.webm 12 331 numbers
cd ../r2 && python3 -I pack.py $G/tube.mp4 0 361 numbers && python3 -I pack.py stage/tube.webm 0 361 numbers
rm -f $G/old.* $G/*.meta.txt ../r1/stage/old.* stage/old.*; ls $G
