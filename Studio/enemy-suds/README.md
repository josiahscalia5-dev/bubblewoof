# Suds, the foam enemy: put away for now

The owner on 22 December: "Make sure you get rid of the enemy for now in my screens. I don't want them in my screens for now."

So he is **not in the game**. Everything he needs is kept here, finished and tested, in case the owner wants him back later.

| File | What it is |
| --- | --- |
| `suds.js` | how he behaves (`TUNE` at the top) and how he is painted |
| `suds.webp` | his picture, made from the owner's artwork (`Studio/video-copy/suds/suds.png`) |
| `suds-test.cjs` | the test that he is always fair |
| `with-him.patch` | the few lines the game itself needs for him (`room.js`, `sound.js`, `app.js`, `index.html`, `ride.cjs`) |

## How to bring him back (only if the owner asks)

1. `git apply Studio/enemy-suds/with-him.patch` from the top folder of the repository.
2. Copy `suds.js` to `Game/web/suds.js`, `suds.webp` to `Game/web/art/suds.webp`, `suds-test.cjs` to `Game/test/suds.cjs`.
3. In the workshop set `ON=True` in `suds/foes.py` and run `bash suds/numbers.sh`: it writes his attacks and his golden buttons into the two room films.
4. `node Game/test/suds.cjs`, `node Game/test/ride.cjs`, `node Game/test/files.cjs`.
