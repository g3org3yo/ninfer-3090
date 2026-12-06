# local/ — the sync tooling for our fork

Everything in this repo that is *ours*:

```
webui/                      NInfer Studio dashboard (chat, telemetry, vision) — ours
start_studio.bat            launcher: engine :8082 + UI :8090, closes both on exit
stop_studio.bat             stop both
NInfer Studio*.bat          desktop-friendly variants of the same launcher
studio_foreground.py        runs the UI in the foreground (no window juggling)
local/sync-upstream.bat     pull upstream, keep ours
local/test_engine_ownership.py  offline test: engine stop/start during a model load
```

Upstream (`ashalliants/ninfer-3090`) has no `webui/`, no `local/` and no `NInfer Studio*.bat`,
so an upstream update cannot collide with any of it.

## Branches

| branch | contents | updated by |
|---|---|---|
| `master` | pure upstream | `local\sync-upstream.bat` (fetch refspec, no checkout) |
| `icarus` | `master` + our Studio commit | rebased onto `master` by the same script |

Work on `icarus`. Nothing of ours is ever committed to `master`.

## Updating

```
local\sync-upstream.bat
```

It refuses to run with uncommitted tracked changes, never checks `master` out (that would
delete our files from disk), and rebases our single commit back on top.

A rebase conflict is impossible in theory — ours are new files upstream never creates — so
if one appears, `git rebase --skip` and check `git status`; never edit upstream files.

## Publishing after a sync

The rebase rewrites our single commit, so the branch needs a force push:

```
git push origin master
git push --force-with-lease origin icarus
```

## Picking a model

`F:\Projects\Models\START-MODEL.bat` (or `START-NINFER.bat`) lists every `.ninfer` artifact it can
find under `ninfer-3090\models` and `F:\Projects\Models`, and starts `start_studio.bat` with
`NINFER_MODEL` set: `webui\server.py` reads that variable before its built-in two names, and
`launcher.py` reuses the same constant, so the engine and the Studio always agree.

`models\` is empty right now — the 3090 box keeps GGUF checkpoints, which this engine cannot serve.
Keep the `.ninfer` artifacts here (not on a network drive) when you want the menu to list them.

## Engine binaries

`dist/` holds downloaded `ninfer` release builds and is git-ignored. A source update does not
change the engine: replace the folder with a newer release when you want one.
