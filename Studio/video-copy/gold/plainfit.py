import sys,runpy,json
sys.argv=['ringtop.py','none']
g=runpy.run_path('/tmp/claude-0/s/518830892029/scratchpad/gold/ringtop.py');np,cv2=g['np'],g['cv2']
for f,r0,c0 in ((200,170,(290,300)),(201,185,(293,300)),(202,200,(297,300)),(203,225,(304,300)),(204,265,(310,300)),(205,310,(310,300)),(31,187,(240,305)),(32,212,(240,305)),(33,250,(240,305)),(34,305,(240,305))):
    print(f,[round(v,2) for v in g['circle'](f,r0,c0)])
