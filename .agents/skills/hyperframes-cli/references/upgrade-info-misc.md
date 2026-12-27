# info, upgrade, compositions, docs, benchmark, telemetry, asset preprocessing

Catch-all reference for commands that don't fit the main dev loop.

## info

```bash
npx hyperframes@0.10.79 info                   # project metadata
npx hyperframes@0.10.79 info ./my-video        # specific project
npx hyperframes@0.10.79 info --json
```

Prints **project** metadata: name, resolution, duration, element counts by type, track count, and total project size. Project-level — not environment. For environment health use `doctor`.

## upgrade

```bash
npx hyperframes@0.10.79 upgrade                # check + interactive prompt
npx hyperframes@0.10.79 upgrade --check        # check and exit, no prompt (agent-friendly)
npx hyperframes@0.10.79 upgrade --check --json # machine-readable: current / latest / updateAvailable
npx hyperframes@0.10.79 upgrade --yes          # print upgrade commands without prompting
```

Compares the installed CLI version against npm latest.

## compositions, docs

```bash
npx hyperframes@0.10.79 compositions           # list compositions in project
npx hyperframes@0.10.79 compositions --json
npx hyperframes@0.10.79 docs                   # list available topics
npx hyperframes@0.10.79 docs rendering         # print one topic inline in the terminal
```

`compositions` lists every `data-composition-id` in the project (including sub-comps) with duration, resolution, and element count.

`docs` prints inline documentation **in the terminal** — it does not open a browser. Topics: `data-attributes`, `examples`, `rendering`, `gsap`, `troubleshooting`, `compositions`. Run without a topic to see the list.

## benchmark

```bash
npx hyperframes@0.10.79 benchmark              # run the preset matrix in current project
npx hyperframes@0.10.79 benchmark ./my-video   # specific project
npx hyperframes@0.10.79 benchmark --runs 5     # repeat each config N times (default 3)
npx hyperframes@0.10.79 benchmark --json
```

Renders the project with 5 preset configurations — `30fps draft 2w`, `30fps standard 2w`, `30fps high 2w`, `30fps standard 4w`, `60fps standard 4w` — and prints a comparison of render speed and output file size. Use it to find the fastest acceptable preset for your machine. Not a single-render-with-stage-breakdown.

## telemetry

```bash
npx hyperframes@0.10.79 telemetry status      # show telemetry state
npx hyperframes@0.10.79 telemetry disable     # disable anonymous usage telemetry
npx hyperframes@0.10.79 telemetry enable      # re-enable telemetry
```

Telemetry is anonymous usage counters only. Disable globally with `HYPERFRAMES_NO_TELEMETRY=1` if env-var control is preferred over the subcommand.

Events include two fingerprint properties used to distinguish managed-sandbox runs from real laptops — no PII, no env-var **values**, only existence checks:

- **`sandbox_runtime`**: `gvisor` / `firecracker` / `docker` / `kvm` / `wsl` / `null`. gVisor via kernel string + `/proc/version`. Firecracker via `/dev/vsock` + DMI sys_vendor. Docker via `/.dockerenv` + cgroup.
- **`agent_runtime`**: `claude_code` / `codex` / `cursor` / `copilot_agent` / `jules` / `replit` / `devin` / `aider` / `gemini_cli` / `hermes` / `openclaw` / `null`. Detected by the existence of well-known vendor env vars; the values themselves are never read.

## Asset Preprocessing

```bash
npx hyperframes@0.10.79 tts
npx hyperframes@0.10.79 transcribe
npx hyperframes@0.10.79 remove-background
```

These produce assets (narration audio, word-level transcripts, transparent video) that get dropped into a composition. Each may download its own model on first run.

For voice selection, Whisper model rules, output format choice, and the TTS → transcript → captions chain, invoke the `hyperframes-media` skill. This skill stays focused on the dev loop.
