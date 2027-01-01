<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-logo-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-logo-light.png">
    <img src="assets/freefall-logo-light.png" alt="Freefall" width="300">
  </picture>
</h1>

<p align="center">
  <a href="https://github.com/sathvikkasanagpttu/freefall/actions/workflows/ci.yml"><img src="https://github.com/sathvikkasanagpttu/freefall/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
  <img src="https://img.shields.io/badge/version-0.3.3-green" alt="Version 0.3.3">
  <img src="https://img.shields.io/badge/macOS-14%2B%20(Apple%20silicon)-black?logo=apple" alt="macOS 14+ Apple silicon">
  <img src="https://img.shields.io/badge/Windows-preview-0078D4" alt="Windows preview">
  <img src="https://img.shields.io/badge/Linux-preview-555555" alt="Linux preview">
</p>

<p align="center"><b>Open-source voice and screen agent. Talk, it clicks.</b></p>

<p align="center">
  <img src="assets/freefall-hook-talk-small.gif" alt="Freefall in motion: speak what you want and the companion moves to the right spot on screen." width="420">
</p>

Freefall streams your screen and voice to any model — OpenAI, Anthropic, Google Gemini, OpenRouter, DeepSeek, your ChatGPT plan (via Codex CLI), or a local server (Ollama, LM Studio, vLLM) — starts acting as commands stream in, and delegates quick judgments to a fast decision model. No vendor SDKs; every adapter is a thin HTTP client.

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-readme-hero-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-readme-hero-light.png">
    <img src="assets/freefall-readme-hero-light.png" alt="Freefall hero illustration: spoken request moves the Freefall cursor to a directory search field." width="820">
  </picture>
</p>

## Contents

- [Quick Start](#quick-start)
- [How It Works](#how-it-works)
- [The macOS App](#the-macos-app)
- [Command Line](#command-line)
- [Live Mode (preview)](#live-mode-preview)
- [Models, Decisions & Speech](#models-decisions--speech)
- [MCP Server](#mcp-server)
- [Command Grammar](#command-grammar)
- [Privacy & Safety](#privacy--safety)
- [Repository Layout](#repository-layout)
- [Contributing](#contributing)
- [License](#license)

## Quick Start

Version **0.3.3** (1 Jan 2027). **macOS 14+ on Apple silicon** (Intel Macs are not supported). Windows (unsigned MSI) and Linux x86_64 (AppImage) previews are on the [releases page](https://github.com/sathvikkasanagpttu/freefall/releases/latest).

### macOS

**One-line installer** (verifies SHA-256 before installing, no `sudo`, clears quarantine):

```bash
curl -fsSL https://walidboulanouar.github.io/freefall/install.sh | sh
```

**DMG:** Download [Freefall-macOS.dmg](https://github.com/sathvikkasanagpttu/freefall/releases/latest/download/Freefall-macOS.dmg), drag to **Applications**, open once, then go to **System Settings > Privacy & Security > Open Anyway** (unsigned build; macOS 14 also supports right-click > Open).

**From source** (requires Command Line Tools via `xcode-select --install` and Python 3.11+ or [uv](https://docs.astral.sh/uv/) — no Xcode needed):

```bash
git clone https://github.com/sathvikkasanagpttu/freefall && cd freefall
make app                      # builds .venv brain + signed app/build/Freefall.app
open app/build/Freefall.app
```

On first launch, **See it work first** runs a scripted dry run with no key or permissions. Onboarding then requests permissions, lets you pick a model (or **Demo** / **Local**), saves keys in your login Keychain, discloses what leaves your Mac, and runs a dry run on your real screen.

### Terminal only (no app)

Use `make demo-offline` to preview the scripted commands with a synthetic frame. It requires no active display and does not execute the commands.

```bash
make demo                     # scripted offline dry run, no key needed
make doctor                   # check permissions, keys, and models
freefall doctor --ping        # test provider access (may incur charges)
freefall doctor --ping --ping-spec gemini:YOUR_MODEL_ID
```

### Linux preview

The installer puts the AppImage at `~/.local/bin/freefall` (or `chmod +x Freefall-linux-x86_64.AppImage`). Try the offline simulated demo in two terminals:

```bash
# Terminal 1
freefall brain --provider fake:demo --decider local

# Terminal 2
freefall client --fake --mode dry-run --text hi
```

### Setting up with an AI coding agent

An agent can install/build Freefall and inspect `~/Library/Application Support/Freefall/readiness.json` or `make doctor`, but **you** must grant macOS permissions to **Freefall** itself (not Terminal, iTerm, Ghostty, Cursor, or VS Code):

1. Pick a model and paste its key (or pick **Demo** / **Local**).
2. Review and accept the data-sharing disclosure.
3. Enable **Freefall** under **System Settings > Privacy & Security** for **Screen & System Audio Recording** (then **Quit & Reopen**), **Accessibility** (called *System & App Protection Override* on macOS 27.3+), and **Microphone**.

## How It Works

<p align="center">
  <img src="assets/freefall-feature-how-it-works.png" alt="How Freefall works: screen stream and voice feed a planner and fast decision model, each command line passes a safety gate to the executor, and fresh frames flow back.">
</p>

```mermaid
flowchart LR
    S[Screen stream<br/>change-gated, timestamped] --> P
    V[Voice<br/>partial transcripts] --> D
    D{Decision model<br/>for me? done? risky?} --> P
    P[Planner model<br/>one command per line] -->|each line as it is written| G
    D --> G
    G[Safety gate<br/>rules, risk, confirmation] --> E[Executor<br/>mouse and keyboard]
    E --> M[Your Mac]
    M -->|fresh frames| S
    U[You: Esc twice,<br/>mouse or keyboard] -.->|stop or pause| E
```

### Why it feels fast

- **Continuous screen:** Change-gated, downscaled, timestamped ScreenCaptureKit frames instead of turn-based screenshots.
- **Streaming dispatch:** Each command line (`click`, `type`, `press`, …) runs the moment it finishes streaming.
- **Fast decision model:** Bounded yes/no and pick-one checks run on a typed decision backend instead of the planner (e.g., 736 ms vs. 2,619 ms single-run comparison on OpenAI Decisions vs. Responses).
- **Overlapped safety:** Risk checks evaluate each line as it arrives rather than waiting for the full reply.

Measured from releasing talk keys to the first acknowledged action (20 runs on Apple M1 Pro, offline, 20 ms simulated app ack; see [BENCHMARKS.md](BENCHMARKS.md) and `make bench-speed`):

| Request | Freefall alone | With measured model times |
|---|---:|---:|
| Instant command ("scroll down"), no model | 23 ms p50, 27 ms p95 | 24 ms p50, 33 ms p95 |
| Type into a field (element command) | 46 ms p50, 56 ms p95 | 1,232 ms p50, 1,408 ms p95 |
| Click a pixel (waits for safety decision) | 45 ms p50, 49 ms p95 | 1,678 ms p50, 1,816 ms p95 |

*(Model time-to-first-token above uses Gemini 3.1 Flash Lite via OpenRouter ~1.2 s median; pixel click adds ~0.4 s safety decision. Speech-to-text time is not included.)*

## The macOS App

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/freefall-app-popover-dark.png">
    <source media="(prefers-color-scheme: light)" srcset="assets/freefall-app-popover-light.png">
    <img src="assets/freefall-app-popover-light.png" alt="Freefall menu-bar popover with request field, mode switch, and running task steps." width="360">
  </picture>
  <img src="assets/freefall-app-onboarding-light.png" alt="Freefall onboarding screen for picking a provider, model, and Keychain API key." width="440">
</p>

The menu-bar app lives in `app/` (Swift, macOS 14+).

```bash
make app                      # release build, stable local signing identity
make app-debug                # faster debug build, stable local signing identity
make app-adhoc                # ad-hoc signed (macOS drops permissions on rebuild)
make forget-signing           # delete the local signing identity keychain
```

`make app` signs with a self-signed local identity (`app/scripts/local-identity.sh`) so Screen Recording, Accessibility, and Microphone grants survive rebuilds. It stays on your Mac and is not a Developer ID.

- **Auto-managed brain:** If nothing listens at `ws://127.0.0.1:8765/v1/session`, the app starts `.venv` automatically and passes Keychain keys only as env vars to that process (logs: `~/Library/Logs/Freefall/brain.log`). To run your own brain, export keys first and run `freefall serve --provider ... --decider ...`.
- **Push to talk:** Hold **⌃Space** (default; **⌃⇧Space** when multiple keyboard layouts are enabled) or type in the popover.
- **Spoken replies:** Off by default; enable in **Settings > Voice** for offline macOS speech or optional OpenAI voice. **⌃Space** or **Esc** interrupts immediately.
- **STT language:** Set `stt_language = "fr"` (ISO 639-1) in `~/.config/freefall/config.toml` or `FREEFALL_STT_LANGUAGE=fr` for push-to-talk models.

### Four modes

<p align="center">
  <img src="assets/freefall-feature-modes.png" alt="Dry-run, Background, and Drive modes overview.">
</p>

| Mode | Behavior | Your pointer | Your input |
|---|---|---|---|
| **Dry-run** | Plans and shows companion at target; posts nothing | Untouched | Stops command |
| **Background** *(default)* | Acts inside target app via Accessibility / app-targeted input | Never moves | Keep working in other apps |
| **Drive** | Uses real mouse and keyboard (opt-in in Settings) | Moves | Takes over immediately |
| **Guide** | Explains and draws arrows/circles/highlights; never acts | Never moves | Follow along |

Actions requiring confirmation show a countdown pill with **Cancel** and **Now**:

<p align="center">
  <img src="assets/freefall-app-confirm-light.png" alt="Confirmation pill asking before pressing Search with Cancel and Now buttons." width="600">
</p>

The companion reflects agent state at a glance:

<p align="center">
  <img src="assets/freefall-app-states-dark.png" alt="Freefall companion states: Idle, Listening, Thinking, Working, Paused, Error, Done.">
</p>

### Permissions, headless client & tests

| Permission | Purpose |
|---|---|
| Screen Recording | Capture frames (quit & reopen after granting) |
| Accessibility | Press/focus/insert text, post input, detect takeover |
| Microphone | Push to talk (open only while shortcut is held) |
| Input Monitoring | Only if macOS refuses the listen-only input tap |

```bash
app/build/freefall-client doctor
app/build/freefall-client connect --brain ws://127.0.0.1:8765 --mode background --target-app FixtureApp
cd app && ./scripts/test.sh   # offline Swift tests (use instead of plain `swift test` with CLT)
```

## Command Line

Install manually if you don't use `make app`:

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"       # add ,voice for mic: ".[dev,voice]"
```

Run tasks (CLI defaults to dry-run until you pass `--live` and confirm; press **Esc twice** within 1 s to stop):

```bash
export OPENROUTER_API_KEY=... OPENAI_API_KEY=...

freefall run --dry-run --text "search for Jev in the browser" \
  --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna

freefall run --live --text "search for Jev in the browser" \
  --provider openrouter:anthropic/claude-haiku-5.5 --decider openai:gpt-6-luna

freefall run --voice --provider gemini:gemini-3.1-flash-lite
freefall run --voice-file hello.wav --provider gemini:gemini-3.1-flash-lite
freefall run --voice-file hola.wav --stt whisper-local --stt-language es
freefall replay runs/         # six-clock timing table
```

Hide apps from capture with `--exclude-app <bundle id>`. With `run --voice`, Freefall keeps listening through transient STT/decision failures; `run --voice-file` exits `3` if STT/decision failed with no accepted request, or `1` for silence/background speech.

### Voice that stays on your Mac (`whisper-local`)

`--stt whisper-local` (**Settings > Voice > Voice stays on this Mac**) sends audio strictly to a loopback Whisper server (`127.0.0.1` or `::1`), ignoring proxies and redirects and sending no key. Live mode is refused while active. Tested with `whisper.cpp` v1.9.5 (`d1be6fde11ac6e0407606b4e42fe72d34add8037`):

```bash
git clone --depth 1 --branch v1.9.5 https://github.com/ggml-org/whisper.cpp
cmake -S whisper.cpp -B whisper.cpp/build -DCMAKE_BUILD_TYPE=Release -DWHISPER_BUILD_SERVER=ON -DWHISPER_SDL2=OFF -DWHISPER_CURL=OFF
cmake --build whisper.cpp/build -j 8 --target whisper-server
curl -L --fail -o whisper.cpp/models/ggml-base.bin \
  https://huggingface.co/ggerganov/whisper.cpp/resolve/5359861c739e955e79d9a303bcbc70fb988958b1/ggml-base.bin
whisper.cpp/build/bin/whisper-server --host 127.0.0.1 --port 8178 \
  --inference-path /v1/audio/transcriptions -l auto -m whisper.cpp/models/ggml-base.bin
freefall doctor --stt whisper-local --stt-language es
```

Override the port with `FREEFALL_WHISPER_LOCAL_BASE_URL=http://127.0.0.1:PORT/v1`. Use a multilingual model (not `.en`) and `-l auto` for non-English audio.

### Per-app notes

Scoped instructions stored in `~/.freefall/app-notes.json` (up to 10 apps, 5 notes each) and sent only when that app is the target or frontmost. They never disable confirmations. Disable globally with `app_notes = false`.

```bash
freefall notes add Mail "Sign emails with 'Best, Sam'"
freefall notes
freefall notes remove Mail    # or: freefall notes clear
```

## Live Mode (preview)

Live mode keeps a single realtime multimodal model connected — hearing you continuously, watching the screen (~1 fps while talking), and acting via tool calls (`act`, `find`, `check`, `say`, `task`) through the same safety gate and modes. Raw coordinates are only accepted near something `find` returned.

- **Providers** (`live_provider` in `freefall.toml`): `gemini-live:<model>` *(default)*, `openai-realtime:<model>`, `qwen:<model>` *(experimental/untested)*, `fake:fixture` *(offline tests)*.
- **Enable:** Click **Live** in the app popover, or run `app/build/freefall-client connect --target-app FixtureApp --mode background --live` (headless sends no mic audio).
- **Benchmark:** `freefall bench live` (add `--clients headless,overlay` to include the overlay).

*(Preview status: OpenAI Realtime has not been run against the live API yet.)*

## Models, Decisions & Speech

### Planner providers (`--provider`)

| Provider string | Backend |
|---|---|
| `openai:<model>` | OpenAI Responses API (streamed) |
| `openai-realtime:<model>` | OpenAI Realtime WebSocket |
| `anthropic:<model>` | Anthropic Messages API (streamed) |
| `gemini:<model>` | Google Gemini (streamed) |
| `gemini-live:<model>` | Gemini Live API (audio + frames) |
| `gemini-computer-use:<model>` | Gemini Computer Use |
| `openrouter:<model id>` | Any OpenRouter model (e.g., `openrouter:anthropic/claude-haiku-5.5`) |
| `deepseek:<model>` | DeepSeek Chat Completions (`deepseek-flash`; `deepseek-v4-pro` lacks vision) |
| `ollama:<model>`, `lmstudio:<model>`, `vllm:<model>`, `openai-compatible:<model>` | Local or self-hosted OpenAI-compatible servers |
| `chatgpt:` or `chatgpt:<model>` | ChatGPT plan via local Codex CLI (`codex login`, locked down, no API key) |

### Decision backends (`--decider`)

- `openai:gpt-6-luna` — OpenAI Decisions API
- `structured:<provider string>` — JSON decisions from any planner provider
- `jev` — TypeSafe
- `jev:openrouter:typesafe/jev-1.14` — Jev via OpenRouter's Decisions API
- `nemotron` — Local NVIDIA Nemotron 3.5 Decision 8B (`FREEFALL_NEMOTRON_BASE_URL`, default `http://127.0.0.1:8000/v1`, text only)
- `local` — Offline heuristics (default when no key is set)

### Speech-to-text (`--stt`)

Cloud options: `openai:gpt-4o-mini-transcribe` *(default)*, `deepseek:asr` *(auto-used when DeepSeek is the model and no OpenAI key is set)*, `gemini:<model>`, or `whisper-local`.

On-device models (downloaded from Hugging Face, SHA-256 verified, offline after install; Live mode stays off):

| Model | Download | Notes |
|---|---|---|
| `parakeet:v3` | 670 MB | Recommended; 25 European languages |
| `canary:180m-flash` | 580 MB | `en`, `fr`, `de`, `es` (follows `stt_language`) |
| `whisper:small` | 250 MB | 99 languages; weaker on single words |
| `whisper:turbo` | 1.1 GB | 99 languages; slow on Intel Macs |

```bash
freefall speech-model install parakeet:v3
freefall serve --stt parakeet:v3
freefall speech-model remove parakeet:v3
```

### API keys & optional pointer lane

- Keys are read from env vars at call time (`OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `DEEPSEEK_API_KEY`, …) and never written to disk. See [.env.example](.env.example). Override variable names with `--key-env anthropic=MY_CLAUDE_KEY`.
- **Pointer lane (Dexter-1):** Set `FREEFALL_POINTER=dexter` and `FREEFALL_DEXTER_URL=ws://host:port/ws` to enable `point "Click the \"Apply\" button"`. For remote hosts use `wss://` (or an SSH tunnel) with `DEXTER_SERVER_KEY` / `FREEFALL_DEXTER_KEY`; `ws://` to non-local hosts is refused unless `FREEFALL_DEXTER_ALLOW_CLEARTEXT=1`.

## MCP Server

Serve MCP over stdio with `freefall mcp`, or local HTTP with a bearer token:

```bash
export FREEFALL_MCP_TOKEN="$(openssl rand -hex 32)"
freefall mcp --http 127.0.0.1:8766   # Authorization: Bearer <token> -> /mcp
```

**Claude Code:** `claude mcp add freefall -- freefall mcp`

**Codex (`~/.codex/config.toml`):**

```toml
[mcp_servers.freefall]
command = "freefall"
args = ["mcp"]
```

**Cursor (`.cursor/mcp.json`):**

```json
{ "mcpServers": { "freefall": { "command": "freefall", "args": ["mcp"] } } }
```

| Tool | Purpose |
|---|---|
| `freefall_observe` | Latest screen frame, label, mode, and tasks |
| `freefall_run_task` | Start a task (`text`, `mode`, optional `provider`/`decider`) |
| `freefall_task_status`, `freefall_tasks` | Inspect one or all tasks |
| `freefall_act` | Send validated command lines through the safety gate |
| `freefall_decide` | Ask the decision model typed questions about the current frame |
| `freefall_point` | Run one mouse step through the optional pointer lane |
| `freefall_stop` | Stop planner and cancel pending commands |
| `freefall_set_mode` | Switch `dry-run`, `background`, `drive`, or `guide` while idle |

With `freefall serve` and the app connected, MCP drives the app through the same brain; standalone, it captures the screen and stays dry-run only.

## Command Grammar

```text
move X Y            click X Y [left|right|middle] [xN]     double X Y
drag X1 Y1 X2 Y2    scroll X Y DX DY                        type "text"
press KEY[+KEY]     hold KEY | release KEY                  wait MS
hold mouse [left|right|middle] | release mouse
inspect X Y W H     say "short spoken reply"                done "summary"
task add "..." | task activate ID | task done ID | note "..."
point "Click the \"Apply\" button"                          (pointer lane)
press #N            type #N "text"      focus #N            (accessibility element)
open "Safari" | open "Downloads" | open "https://..." | open "mailto:..."
point X Y ["label"] | point #N ["label"]                    (Guide mode only)
circle X Y R        arrow X1 Y1 X2 Y2   highlight X Y W H   clear
```

Coordinates are screenshot pixels mapped to screen points. When targeting one app, `#N` references accessibility elements that are re-verified before acting.

### Instant commands (no model call)

| Say or type | Runs |
|---|---|
| `scroll up` / `down [N]`, `scroll down a bit` | `scroll` at pointer (PTT) or screen center |
| `next tab`, `previous tab` | `press control+tab` / `press control+shift+tab` |
| `zoom in`, `zoom out` | `press cmd+=` / `press cmd+-` |
| `press cmd+t`, `press return` | `press ...` |
| `click`, `double click`, `right click` | At pointer on PTT release |
| `type hello`, `type "see you at 5, ok"` | `type "..."` |
| `open Safari`, `open Downloads`, `open example.com` | `open "..."` (supports localized macOS names, `https://`, and `mailto:` with `subject`/`body`) |
| `again`, `a little more` | Repeats last scroll (or half) within 15 s |

## Privacy & Safety

Before sending the first frame, Freefall asks for explicit consent naming the destination provider(s). On macOS, the menu bar continuously displays what is shared and with whom. On Windows/Linux previews, consent is saved in `~/.freefall/client-consent.json` (pass `--yes` for non-interactive runs).

| Data | Whole screen *(default)* | Private mode *(one app)* |
|---|---|---|
| Screen frames | All windows on active display | Selected app only (rest masked black) |
| Voice | While holding talk shortcut, or during Live mode | Same |
| Accessibility text | Target app; never password fields | Target app only; never password fields |

Use a local model (and on-device STT or `whisper-local`) to keep everything on your machine.

- **Safe defaults:** Background mode in the app; dry-run in the CLI unless `--live` is passed and confirmed.
- **Confirmations:** Asks before sending, deleting, purchasing/paying, entering credentials, quitting apps, or closing windows/tabs (Settings > Safety can disable the first four, not quitting/closing).
- **Kill switch:** **Esc twice** within 1 s stops everything and releases held keys (`--live` requires listening for it).
- **Your input wins:** Moving the mouse or typing stops Dry-run, Drive, and CLI runs. Set **Pointer tolerance** to *Assistive* for gamepads/head pointers.
- **Passwords excluded & no telemetry:** Secure field values are never read or sent. Timing logs stay locally under `runs/`.
- **Local MCP:** HTTP binds to `127.0.0.1` and requires a bearer token.

Report vulnerabilities privately — see [SECURITY.md](SECURITY.md).

## Repository Layout

| Path | Purpose |
|---|---|
| `src/freefall/` | Python brain, providers, decision backends, safety gate, STT, and MCP server |
| `app/` | Native macOS Swift menu-bar app (`FreefallApp`), `FixtureApp`, and `freefall-client` |
| `clients/` | Rust workspace (`protocol`, `core`, `windows`, `linux`, and `brain/` parity crates) |
| `protocol/` | Shared JSON Schema wire specification (`v1`) |
| `tests/` | Offline Python test suite and benchmarks |
| `scripts/` | Build, DMG packaging, benchmarking, and CI gate scripts |
| `docs/` | Architecture, app signing, drawing, and protocol documentation |

## Roadmap

- Signed and notarized app downloads
- Expanded MCP tools and remote brains
- More providers and decision backends
- Published cross-model latency benchmarks

## Contributing

Pull requests and issue reports are welcome. Tests run offline with no network or injected input. See [CONTRIBUTING.md](CONTRIBUTING.md) for setup, CI checks (`make ci`), and review policy (outside PRs are ported with co-author attribution).

```bash
make test                     # Python tests + Swift tests
```

## License

MIT — see [LICENSE](LICENSE).

The optional pointer lane connects to [Dexter-1 0.8B](https://huggingface.co/SteelmanLabs/Dexter-1-0.8B) by Steelman Labs ([server code](https://github.com/Steelman-Labs/dexter)), licensed under Apache 2.0 (not bundled).
