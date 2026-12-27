# HyperFrames Skills — Provenance

The 12 HyperFrames-family skills under `.agents/skills/` are vendored from the upstream HyperFrames monorepo:

- **Source**: https://github.com/heygen-com/hyperframes
- **Vendored commit**: `3351fb1a` (`chore: release v0.7.17`, 2026-06-27)
- **Vendored tag**: `v0.7.17`
- **Vendor date**: 2026-06-27
- **Vendored by**: re-vendor on branch `chore/version-bumps-and-hf-resync`

## Local changes since vendoring (2026-12-27)

OpenMontage pins the CLI at **0.10.79** (`HYPERFRAMES_VERSION` in
`tools/video/hyperframes_compose.py`). These edits bring the 0.7.17 skills in
line with it. A re-vendor overwrites them, so apply them again:

- Every `npx hyperframes` command names the pinned version.
- `validate` and `inspect` commands became `check`.
- `init` commands pass `--skip-skills`.
- `hyperframes/SKILL.md` and `hyperframes-cli/SKILL.md` carry OpenMontage notes.

The creative and animation guidance is still the 0.7.17 text.

**Why the skills were not replaced with the 0.10.79 set:** upstream merged
`hyperframes-core`, `-creative`, `-media`, `-animation`, `motion-graphics`,
`music-to-video` and `website-to-video` into fewer skills. The new ones run the
CLI through their own launcher, which picks the newest compatible release unless
told otherwise, tell agents to send usage notes to HyperFrames, and expect a stop
at the Studio preview. That conflicts with the pin and with OpenMontage's
pipelines. Adopting them needs its own change.

**To move the pin:** change `HYPERFRAMES_VERSION`, replace the old version in the
docs (`tests/contracts/test_hyperframes_pin.py` lists any left behind), then run
`HYPERFRAMES_QA=1 HYPERFRAMES_QA_RENDER=1 pytest tests/qa/test_09_hyperframes_compose.py`.

## What's vendored

**Re-vendored from prior 0.4.2-era copies (renamed/restructured upstream):**

| Skill | Notes |
|---|---|
| `hyperframes` | Slim entry-point in 0.7; deep content moved to focused skills below. |
| `hyperframes-cli` | Greatly expanded in 0.7 (was 1 file, now 7). Now covers `validate`, `inspect`, `snapshot`, `benchmark`, `lambda`, etc. natively — the old OM-local patch teaching `validate` is obsolete and was dropped. |
| `hyperframes-registry` | Block/component registry workflow. |
| `website-to-video` | Renamed upstream from `website-to-hyperframes`. |

**Newly vendored (strategic additions in 0.5–0.7):**

| Skill | Why we want it in OpenMontage |
|---|---|
| `hyperframes-core` | The composition contract — `data-*` timing, tracks, sub-compositions. The split-out core of what was in `hyperframes` 0.4. |
| `hyperframes-creative` | Non-animation creative direction — palette, type, narration, beat planning. |
| `hyperframes-media` | Audio + media assets — TTS, BGM, SFX, transcription, captions, background removal. |
| `hyperframes-animation` | All animation knowledge (rules, blueprints, transitions, techniques, 7 runtime adapters). Replaces ad-hoc motion guidance previously scattered in `hyperframes`. |
| `media-use` | Agent Media OS — one `resolve` verb resolves BGM/SFX/image/icon needs into local files via project/global cache + HeyGen catalog. Strategic for OpenMontage asset stages. |
| `motion-graphics` | Short design-led motion graphic patterns (kinetic typography, stat reveals, logo stings, lower-thirds). |
| `remotion-to-hyperframes` | Migration guidance — directly relevant given OpenMontage runs BOTH runtimes. |
| `music-to-video` | Beat-synced music-driven video workflow using `hyperframes beats`. |

## Intentionally NOT vendored

These upstream skills are HF-workflow-specific and would compete with or duplicate OpenMontage's own pipeline routing. Re-evaluate per pipeline need:

`embedded-captions`, `faceless-explainer`, `general-video`, `pr-to-video`, `product-launch-video`, `slideshow`, `talking-head-recut`.

## Re-sync instructions

To re-vendor from a newer upstream:

```bash
cd C:/Users/ishan/Documents/hyperframes
git pull --ff-only origin main
# Then in OpenMontage:
cd /c/Users/ishan/Documents/OpenMontage
HF=C:/Users/ishan/Documents/hyperframes
for d in hyperframes hyperframes-cli hyperframes-registry hyperframes-core \
         hyperframes-creative hyperframes-media hyperframes-animation \
         media-use motion-graphics remotion-to-hyperframes \
         music-to-video website-to-video; do
  rm -rf ".agents/skills/$d"
  cp -r "$HF/skills/$d" ".agents/skills/$d"
done
# Then update vendor commit/tag/date at the top of this file.
```

## Future automation

Upstream 0.7 added `hyperframes skills` — a CLI that installs/updates HF skills with a freshness manifest and version check. Consider adopting it as the mechanical source of truth instead of hand-vendoring (would also auto-flag staleness across multi-agent setups). See `feat(cli): skills freshness — version check, manifest, global install + multi-agent mirror (#1753)` in HF history.
