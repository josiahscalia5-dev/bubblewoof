# foes.py : puts Suds' encounters (foes-r1.json, foes-r2.json, made by ways.py) into a room's numbers. Each one brings its own golden buttons; the room's buttons of that time make room for them
import json,os
def add(d,room):
    p='/tmp/claude-0/s/518830892029/scratchpad/suds/foes-'+room+'.json'
    if not os.path.exists(p):return d
    q=json.load(open(p));d['buttons']=[b for b in d['buttons'] if not any(e['instead'][0]<b[0]<e['instead'][1] for e in q)]
    d['foes']=[{k:v for k,v in e.items() if k!='instead'} for e in q];return d
