# Bubble Wash Kingdom: read this first

The owner works on this game from two Claude accounts and switches when one runs out of credits.

**When the owner says "continue" (or "go on", "keep going", anything like it): start working at once, exactly where the last session stopped.
Do not ask what to do, do not start over, do not explain the project back.** Do this:

1. Get the newest work. It is on the branch `claude/intelligent-dijkstra-awkz9d`, which carries on from `claude/dazzling-curie-2jgpty`
   (if `Studio/video-copy/NOW.md` names a newer one, use that. If unsure, the branch with the newest commit is the right one):
   `git fetch origin claude/intelligent-dijkstra-awkz9d && git log -1 --format='%h %cr' FETCH_HEAD`
   If your session has to use a branch with another name, start it from there: `git checkout -B <your branch> FETCH_HEAD`, and write your
   branch's name into the first lines of `NOW.md` and of this file, so the next session finds it. Never push to `main`.
2. Read `Studio/video-copy/NOW.md` (exactly where the work stands and the next step), then `CONTINUE-HERE.md` (what the owner wants, word for
   word, and the rules), then `Studio/video-copy/NOTES.md` (how everything works, numbers, pitfalls).
3. Build the workshop again: `bash Studio/video-copy/setup.sh <your own scratch folder>/bw` (2 to 5 minutes, finished steps come back by
   themselves, all paths in the tools are set to that folder). Read on while it runs.
4. Tell the owner in one or two simple sentences what you are doing now, and go on with the first open step in `NOW.md`.
5. Save to GitHub every 5 minutes and say so. As soon as the workshop stands, start the automatic saver once (it runs by itself, costs no credits,
   log: `<workshop>/autosave.log`): `setsid nohup bash Studio/video-copy/autosave.sh <workshop> >/dev/null 2>&1 &`. After every finished step also
   save by hand: `bash <workshop>/save.sh "what changed"`. Both go to the branch that is checked out, never to `main`. Keep `NOW.md` true at every
   step, because the next switch can come at any moment.

`main` holds an old version with four other rooms. Do not work from its notes.

The rules that count most: the owner's own videos ARE the game, exact copies, nothing redesigned. The pink toy always sits on his bottom, paw
pads in front. Free tools only, spend nothing. Simple words, honest scores out of 10. No pull request unless asked. The repository is public, so
no private data, keys or passwords in it.
