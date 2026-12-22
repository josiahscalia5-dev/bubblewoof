# after the first cut-outs are done: him in the pictures before (1..43) as well
while pgrep -f "cut.py 2 4[45] 112 2" >/dev/null; do sleep 2; done
python3 -I cut.py 2 1 44 2 > cut2.log 2>&1 & python3 -I cut.py 2 2 44 2 > cut3.log 2>&1 & wait; echo done > cut.done
