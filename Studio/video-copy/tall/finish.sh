# finish.sh : what is still missing of the sharpened strips, then all tall pictures of the opening (tall/film)
cd /tmp/claude-0/s/518830892029/scratchpad; for i in 0 1 2 3; do python3 -I tall/tall.py strips $i 4 330 398 > tall/s$i.log 2>&1 & done; wait
for i in 0 1 2 3; do python3 -I tall/tall.py make $i 4 > tall/m$i.log 2>&1 & done; wait; echo "tall pictures: $(ls tall/film | wc -l), strips $(ls tall/up/top | wc -l) $(ls tall/up/low | wc -l)"
