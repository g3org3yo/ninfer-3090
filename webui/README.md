# NInfer Studio

Our own web UI for `ninfer-serve` — chat plus live metrics, no external dependencies
(Python standard library only).

```
start_studio.bat      # starts the engine (:8082) and the UI (:8090), opens the browser
stop_studio.bat       # closes both
webui\server.py       # proxy + Prometheus metrics parser
webui\index.html      # the UI
webui\app.js          # streaming chat (SSE), telemetry, vision
```

## What it does

- **Streaming chat** over `/v1/chat/completions`, with `reasoning_content` (thinking) in a
  separate, dim block and `reasoning_effort: none|low|medium|high` from the topbar.
- **Images (vision)**: image button or drag and drop. The server runs with `--vision`, so it
  accepts `image_url` (data URI). The `qwen3_8_27b.ninfer` artifact ships a vision tower.
- **Live metrics** from `/metrics` + `/v1/load`: decode tok/s (sparkline), tok/round,
  generated, prefill tok/s, VRAM, watts, temperature, GPU util, KV pages, context usage,
  speculative backend.
- **No key, no cloud**: the proxy only talks to `127.0.0.1:8082`. If you pass `--api-key` to
  the engine, `set NINFER_API_KEY=...` before `start_studio.bat` (it is never written to a
  config file).

## Engine flags (start_studio.bat)

| flag | why |
|---|---|
| `--spec mtp --draft-tokens 3` | better acceptance on real text (61%) |
| `--prefill-cublas --prefill-chunk 4096` | prefill ~+67% |
| `--max-context 32768 --kv-capacity auto` | 512 KV pages, 3.35 GiB runtime |
| `--vision` | image input; +0.84 GiB tower, still fits in 24 GB |
| `--log-stats-interval-ms 5000` | stats every 5 s in the console |

Measured on the 3090 (24 prompts x 512 tokens, rk4v4, ctx 8192):
`plain 34.0` / `mtp K=3 101.6 (61.4% accept)` / `dflash2 K=7 105.3 (36.6% accept)` decode tok/s.
With a vision request: prefill ~1,500 tok/s, decode ~101 tok/s.

### Swift 1.5 W4A16 (now the default)

`models\Swift-1.5-Qwen3.8-27b.ninfer` — 20.4 GB, Apache-2.0 base, free up to $1M revenue.

| | qwen3_8_27b (rk4v4) | Swift 1.5 W4A16 |
|---|---|---|
| weights | 17.7 GiB | **16.9 GiB** (with vision tower) |
| decode (8 real prompts) | 109.6 tok/s | 107.5 tok/s |
| tok/round @mtp K=3 | 2.85 | **2.90** |
| end-to-end | 100.9 tok/s | 98.1 tok/s |
| vision | yes | yes (`--vision`, +0.2 GiB) |
| thinking | verbose | shorter (58.5% fewer per the vendor) |

Practically the same speed, ~0.8 GiB less VRAM, fewer thinking tokens: Swift is the default,
with an automatic fallback to `qwen3_8_27b.ninfer` when that file is missing.

## Env

```
NINFER_URL       default http://127.0.0.1:8082
NINFER_API_KEY   optional bearer
NINFER_UI_PORT   default 8090
```
