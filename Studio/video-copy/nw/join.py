import json,hashlib,sys
d=sys.argv[1]; r=json.load(open(d+"/resources.json"))["/models/medium"]; b=b""
for c in r["chunks"]:
    p=open(d+"/"+c["hash"],"rb").read(); assert hashlib.sha256(p).hexdigest()==c["hash"]; assert len(b)==c["offsets"][0]; b+=p
assert len(b)==r["size"]; open(sys.argv[2],"wb").write(b); print(len(b),hashlib.sha256(b).hexdigest())
