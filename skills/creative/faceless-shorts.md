# Faceless Shorts (YouTube Shorts / Instagram Reels / TikTok)

The recipe for a vertical, narration-led niche video with no on-camera
presenter: facts, history, finance, science, "top 5", mystery and story
channels. It is a preset, not a new pipeline. It picks an existing pipeline,
the `faceless-shorts` style playbook and a vertical render profile, and sets
the rules every stage must keep.

Read `creative/short-form.md` for the platform research behind these numbers
(hooks, completion rates, safe zones). This file says how to apply it in
OpenMontage.

## When To Use

- The user asks for a faceless, voice-over, "no face" or "faceless channel" video.
- The user asks for a Short, Reel or TikTok that is narrated over visuals.
- The user wants a repeatable series in one niche (same look every episode).

Do NOT use it for talking-head, avatar or podcast clips. Those have their
own pipelines (`talking-head`, `avatar-spokesperson`, `podcast-repurpose`).

## Preset At A Glance

| Setting | Value |
|---------|-------|
| Pipeline | `animated-explainer` (default). `documentary-montage` for music-only mood pieces. `clip-factory` to cut Shorts from an existing long video. |
| Style playbook | `faceless-shorts` (`styles/faceless-shorts.yaml`) |
| Brief `target_platform` | `youtube`, `instagram` or `tiktok` |
| Brief `output_profile` | `youtube_shorts`, `instagram_reels` or `tiktok` (1080x1920, 30 fps) |
| Duration | 20-45 s by default. Platform max is 180 s for Shorts and Reels. |
| Narration | 150-185 wpm. 45 s is about 120-135 words. |
| Captions | Burned in, word-by-word, 3-4 words on screen, keyword highlighted in `#FACC15` |
| Safe zone | 900x1400 centered. Keep the top 210 px and bottom 320 px clear. |
| Loudness | -14 LUFS integrated, -1 dBTP |

## How The Profile Is Picked

`lib/media_profiles.profile_for_brief(brief)` resolves the render profile:

1. `brief.output_profile`, when set. Always set it for Shorts.
2. If `brief.style` is `faceless-shorts`, the vertical profile for the
   platform (`youtube` -> `youtube_shorts`, `instagram` -> `instagram_reels`,
   `tiktok` -> `tiktok`).
3. Otherwise the platform default. `youtube` alone means `youtube_landscape`,
   which is wrong for a Short. This is the most common mistake.

Pass the same profile name to `video_compose` as `profile`, so Remotion and
FFmpeg render at 1080x1920.

## Stage Rules

**Idea / brief.** Write the hook first, as one line that opens a curiosity
gap ("This coin is worth more than your house."). Set `style:
faceless-shorts`, `output_profile`, and `target_duration_seconds`. For a
series, put the series name and episode number in `brief.metadata` so the
look stays fixed across episodes.

**Script.** Structure: hook (0-2 s) -> context (one line) -> 3-5 fast beats
-> payoff -> loop line that leads back into the hook. No intro, no "in this
video", no subscribe ask before the payoff. One idea per sentence; each
sentence becomes about one shot.

**Scene plan.** One shot per 1-3 s. Every shot names its subject and where
it sits in the safe zone. Use stock (`pexels_video`, `pixabay_video`) or
generated stills with push-ins; ask for 9:16 or a center-croppable 16:9
source. No faces looking at camera, so the channel stays "faceless".

**Assets.** Prefix image prompts with the playbook's `image_prompt_prefix`.
Pick TTS through `tts_selector` and announce the provider before any paid
call. `piper_tts` is the free local default; `azure_tts` or `elevenlabs_tts`
when the user has keys and wants a more natural voice. Music: `pixabay_music`
or `music_library`, instrumental only.

**Edit.** Cut on the beat of the narration, not the music. Hard cuts or
whip-pans only; transitions 0.15 s or less. Captions come from
`subtitle_gen` / `transcriber` timings and are burned in.

The Remotion caption defaults are tuned for 16:9 (6 words, 42 px, 80 px from
the bottom, which is inside the platform UI on a phone). Override them in
`edit_decisions.subtitles.caption_props`, which `video_compose` passes to
`CaptionOverlay` as-is:

```json
"subtitles": {
  "caption_props": { "wordsPerPage": 3, "fontSize": 72, "bottomOffset": 480 }
}
```

`bottomOffset: 480` puts the caption block's bottom edge at about y=1440,
inside the safe zone and clear of the bottom 320 px.

**Compose.** `video_compose` with `profile` set to the vertical profile and
`playbook: faceless-shorts`, so the Remotion theme is built from the
playbook's colors and fonts. Check a few stills: captions inside y=1150-1450,
nothing important in the bottom 320 px, text readable on a phone.

**Publish.** Title under 60 characters with the hook's keyword. For YouTube,
the video must be vertical or square and at most 180 s to be classed as a
Short.

## Review Checklist

- [ ] Brief has `style: faceless-shorts` and a vertical `output_profile`
- [ ] Render is 1080x1920 at 30 fps
- [ ] Hook text and voice both land in the first 2 s
- [ ] No shot holds longer than 3.5 s
- [ ] Captions burned in, inside the safe zone, 4.5:1 contrast or better
- [ ] No important content in the top 210 px or bottom 320 px
- [ ] Ends on a payoff or loop line, not a fade-out or outro card
- [ ] -14 LUFS, true peak at or below -1 dBTP
- [ ] Duration at or below the profile's `max_duration_seconds`
