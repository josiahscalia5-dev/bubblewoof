#!/bin/bash
# realtests.sh : all real-time tests of the running game, one after the other -> nw/g/real.log
cd /tmp/claude-0/s/518830892029/scratchpad/r2/stage || exit 1; L=/tmp/claude-0/s/518830892029/scratchpad/nw/g/real.log; : > $L
for h in skip pause all; do timeout 170 node chain.cjs $h >> $L 2>&1 || echo "chain $h ENDED WITH AN ERROR" >> $L; echo "== chain $h done $(date -u +%H:%M:%S)" >> $L; done
for h in none stuck slow busy lost noturn late; do timeout 170 node lazy.cjs $h >> $L 2>&1 || echo "lazy $h ENDED WITH AN ERROR" >> $L; echo "== lazy $h done $(date -u +%H:%M:%S)" >> $L; done; echo ALL DONE >> $L
