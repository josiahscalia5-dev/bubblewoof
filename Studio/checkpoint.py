"""Write one portable Bubble Wash game checkpoint from the current source and event logs."""
from pathlib import Path
from datetime import datetime,timezone
from zipfile import ZipFile,ZIP_DEFLATED
from hashlib import sha256
import sys,json,os
root=Path(__file__).resolve().parent.parent
out=Path(sys.argv[1]).absolute() if len(sys.argv)>1 else root.parent/'Bubble-Wash-Continue.zip'
out.parent.mkdir(exist_ok=True,parents=True)
when=datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')
recordings=Path(sys.argv[2]) if len(sys.argv)>2 else root/'Studio/work'
names=['Wash','Rinse','Spin','Done']
data={}
progress=root/'Progress.md'
latest=progress.read_text().strip() if progress.is_file() else ''
if latest:data['Progress.md']=progress.read_bytes()
preview=root/'Studio/Rooms.jpg'
if preview.is_file():data['Studio/Rooms.jpg']=preview.read_bytes()

for f in sorted((root/'Studio/guides').glob('*.jpg')):data['Studio/guides/'+f.name]=f.read_bytes()
for folder in ('Game/app/src','Game/web','Game/native','Game/scripts','Game/test','Studio/tests'):
 for f in sorted((root/folder).rglob('*')):
  if (not f.is_file() or f.is_symlink() or f.resolve()!=f or
      any(i in {'private','build','.git','node_modules','.gradle','work','__pycache__','.cache'} for i in f.relative_to(root).parts) or
      f.name.lower().endswith(('.local.html','.log','.zip','.apk','.jks','.pem','.key','.env','.pyc','.keystore','.p12','.pass','.idsig','.aab'))) :continue
  data[f.relative_to(root).as_posix()]=f.read_bytes()
for name in ('START-HERE.md','Status.md','Game/.gitignore','Studio/checkpoint.py','Studio/portable.py','Studio/start.html.in','Studio/package.py','Conversation.md'):
 data[name]=(root/name).read_bytes()
logs=root/'Studio/work/Rooms'
saved=logs/'events.jsonl'
prior=saved.read_bytes().splitlines() if saved.exists() else []
events=[]
count=0
for i in range(3600):
 f=logs/f'{i:04d}.json'
 if not f.exists() and i>=len(prior):break
 try:
  raw=f.read_bytes() if f.exists() else prior[i]
  row=json.loads(raw)
  assert row['frame']==i
 except (ValueError,AssertionError):break
 events.append(raw.strip())
 count+=1
if events:data['Studio/work/Rooms/events.jsonl']=b'\n'.join(events)+b'\n'
# Verified recordings live outside the compact game source. Keep their
# fingerprints even if a later computer has the log but no video files.
registry=root/'Studio/recordings.json'
details=json.loads(registry.read_text()) if registry.exists() else {}
for name in names+['Full','Full-HD']:
 movie=recordings/(name+'.mp4')
 if movie.is_file() and not movie.is_symlink() and movie.stat().st_size>=2_000_000:
  details[name]={'bytes':movie.stat().st_size,'sha256':sha256(movie.read_bytes()).hexdigest()}
data['Studio/recordings.json']=json.dumps(details,indent=2).encode()+b'\n'
captured=[sum((logs/f'{i:04d}.png').is_file() and (logs/f'{i:04d}.json').is_file()
              for i in range(room*900,room*900+900)) for room in range(4)]
counts=', '.join(f'{n} {v}/900' for n,v in zip(names,captured))
recorded=', '.join(n for n in names+['Full','Full-HD'] if n in details)
small='''
This compact edition includes the 480 × 848 opening with all 385 frames and stereo audio. The washer scene cuts to the whirlpool at 9.5 seconds. The original high-resolution video is outside this edition.
''' if (root/'Game/web/art/landing.mp4').stat().st_size==4451380 else ''
data['CONTINUE-HERE.md']=f"""# Bubble Wash Kingdom · {when}

This is the editable project. Extract the ZIP into its own folder. The browser game, Android source, art, music, controls and recording tools are included. The exported game, temporary images, rendered videos and signing keys are separate.
{small}
![Wash, Rinse, Spin and Done](Studio/Rooms.jpg)

## Recording progress

- The transfer holds {count:,} of 3,600 event records in Studio/work/Rooms/events.jsonl. The timeline can be recovered from the scripted touches before the video images are finished.
- Frame pairs on the exporting computer at the time of this backup were {counts}. Images stay on that computer.
- Video checksums on record in Studio/recordings.json cover {recorded or 'no completed videos yet'}. An entry identifies an external MP4 and does not put the video in this ZIP.
- The scripted run uses the same steering and jumping controls as a player. The dial starts at 75 seconds. The clean route reaches the basket after 57 seconds and the lift fits in the remaining three seconds of the video.

## Play offline

From the extracted folder, use Node.js 18 or later. The HTML export needs no extra packages.

```sh
sha256sum --check --quiet SHA256SUMS
node Game/scripts/export.cjs
for test in ride rooms collectibles glass framing; do node "Game/test/$test.cjs"; done
```

Open Game/Play.html in a WebGL 2 browser. To package the game and control guide, run `python3 Game/scripts/share.py ../Bubble-Wash-Kingdom.zip`. See START-HERE.md for controls and Status.md for checks.

## Recreate the videos

Use Node.js with Playwright, Chromium, FFmpeg, FFprobe and Python 3. Allow 9 GB for temporary frames. A Linux host with Mesa and surfaceless EGL can set `export BW_GL=mesa` for a faster CPU render. The default uses SwiftShader. Set CHROMIUM if the browser is outside /usr/bin/chromium.

```sh
W=720 H=1280 node Studio/tests/rooms.cjs 0 3600
W=720 H=1280 node Studio/tests/check-frames.cjs 0 3600
for room in 1 2 3 4; do bash Studio/tests/encode-room.sh "$room"; done
bash Studio/tests/full-ride.sh
```

Mesa occasionally leaves a stray one-pixel line in a random frame. check-frames.cjs renders every saved frame again, compares the two and replaces a faulty image. To save time, split rooms.cjs and check-frames.cjs into frame ranges and run one per processor core with `LP_NUM_THREADS=1`.

To regenerate a single room, capture from its first frame to the first frame after it. For Rinse use `W=720 H=1280 node Studio/tests/rooms.cjs 900 1800` then `bash Studio/tests/encode-room.sh 2`. The mixer checks the captured events against the saved timeline. Full exports require all four sets of images. The continuous versions have uninterrupted sound. The four smaller recordings are written into Studio/work/compact.

To check or rebuild the sound timeline without capturing images, run `node Studio/tests/replay-log.cjs`. To render just the music and effects, run `TAKE=Studio/work/Rooms FORMAT=png LOG_ONLY=yes ROOM_COUNT=4 node Studio/tests/mix.cjs`. The raw audio is stereo 48 kHz in 32-bit floating point format.

Create a new compact backup with `python3 Studio/checkpoint.py ../Bubble-Wash-Continue.zip`. The optional second argument names a folder of completed recordings.

To carry the game and small videos together, use `python3 Studio/portable.py ../Bubble-Wash-Continue.zip ../Bubble-Wash-Kingdom.zip Studio/work/compact ../Bubble-Wash-Portable.zip`.

{latest}

Conversation.md records historical project discussion. The playable build is in Game/web.
""".encode()
data['COMPACT.md']=('Portable source checkpoint made '+when+'. See CONTINUE-HERE.md.\n'+small).encode()
data['SHA256SUMS']=''.join(f'{sha256(b).hexdigest()}  {k}\n' for k,b in data.items()).encode()
tmp=out.with_name('.'+out.name+'.part')
with ZipFile(tmp,'w',ZIP_DEFLATED,compresslevel=6) as z:
 for n in ['CONTINUE-HERE.md']+[k for k in data if k!='CONTINUE-HERE.md']:z.writestr(n,data[n])
with ZipFile(tmp) as z:
 assert z.testzip() is None
 assert all(z.read(k)==v for k,v in data.items())
 assert len(z.namelist())==len(data)
 assert z.read('Game/web/art/landing.mp4')== (root/'Game/web/art/landing.mp4').read_bytes()
os.replace(tmp,out)
print(when, out, out.stat().st_size,'bytes',count,'event records, recorded video hashes',list(details))
