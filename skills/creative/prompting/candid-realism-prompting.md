# Candid Realism Prompting — "A Moment, Filmed by Someone Who Was There"

## When to Use

Use when a generated clip must pass as ordinary phone footage rather than as an ad,
a render, or "cinematic AI": UGC-style product clips, POV and hands-only b-roll for
faceless Shorts/Reels, storytime and "day in the life" inserts, reaction moments,
fake-candid hooks. It sits on top of `creative/video-gen-prompting.md` (vocabulary and
the 5-aspect skeleton) and the provider guide for the chosen model.

Do **not** use it for polished brand films, explainers, motion graphics, or any shot
where the brief asks for a lit, composed, "premium" look. Those want
`creative/commercial-product-video.md` and `creative/cinematic.md`.

Works on any model with reference images and native audio (Seedance 2.0, Veo 3.x,
Sora 2, Grok Imagine Video, Kling Omni, Gemini Omni). Muse Video 2 is where the method
was first shown publicly; OpenMontage has no Muse wrapper yet, and none is needed for
the method itself.

Source: Billel (@billelxyz), "AI Realism using Muse 2 (FULL GUIDE)", X, Dec 2026,
which builds on a prompt by @gokayfem. Summarised and adapted here, not copied.

## The Core Idea

The usual realism prompt ("UGC, shot on phone, slightly shaky, realistic skin") gives
a clean, well-lit person reciting to the lens. Technically fine, and instantly read as
an ad. The fix is not a better model or setting. It is describing **a moment of real
life captured by a specific person who was there**, instead of describing an image.

> Don't ask the model for a beautiful image. Ask it for a moment of real life,
> filmed by someone who was there.

## The Six Rules

| # | Rule | Generic (reads as AI) | Specific (reads as real) |
|---|------|------------------------|--------------------------|
| 1 | **Nobody performs for the camera.** Capture a reaction, not a demo. | "She presents the product to camera" | "Her boyfriend films her opening a gift; he stays off camera" |
| 2 | **The camera has an operator** with that operator's flaws. | "Slightly shaky camera" | "Framing follows her a beat late, one misjudged zoom in, autofocus hunts once when she pushes it toward the lens" |
| 3 | **Details are specific and worn.** New and clean looks fake. | "Cozy outfit, realistic skin" | "Pilling cream sweater, chipped nail polish, flyaways escaping a claw clip, yesterday's mascara, redness round the nose" |
| 4 | **The background is alive.** Write the line "Leave the background alive." | "Cozy living room" | "Torn wrapping paper on the floor, two mugs on the table, a radiator under the window, a small tree blinking in the corner" |
| 5 | **The sound is the room's sound.** No music, no clean ad voice. | "Upbeat music, voiceover" | "Paper rustling, radiator ticking, neighbour's TV through the wall, the click of the lid. Two voices with hesitations and breaths; one line starts on the tail of a laugh" |
| 6 | **Characters are locked with a reference sheet.** Text alone yields an average, too-pretty face. | A paragraph describing her | A four-view character sheet passed as a reference image |

Rule 1 matters most. The moment a subject "presents" to the lens, the clip is lost.

## Step 1 — Character Reference Sheet (only when a person is on screen)

Generate one image before any video, with `image_selector` (any model that follows long
prompts; turn any "prompt enhancer" / "magic prompt" option **off**, because it
beautifies the description).

- One photo on a seamless mid-grey backdrop, 16:9, four views of the same person:
  head-and-shoulders portrait, then full length from front, profile and back.
- **The outfit on the sheet is the outfit in the video.** Video models keep both face
  and clothes from the sheet.
- Describe them like someone you would sit next to on the bus: age, origin, build,
  moles, uneven eyebrows, redness, exact nose/jaw/lip shape, worn clothes, chipped
  nails. Never "beautiful", "model", "flawless", "influencer".
- Photography line: real skin with pores and fine hair, never airbrushed, waxy or
  plastic; fabric with creases and pilling; restrained saturation; no text or logos.
- Generate two, keep the one whose apparent age is right.

Sheet prompt skeleton:

```
Character reference sheet: one photograph on a seamless mid-grey studio backdrop, 16:9.
Four views of the same [person]: LEFT a head-and-shoulders close-up facing camera, then
three full-length views at the same scale (front, right profile, back), arms relaxed,
neutral expression.
THE [PERSON]: [age], [origin], [build], [skin + redness/marks], [eyes], [eyebrows],
[nose], [jaw], [lips], [hair + how it is held + flyaways], [outfit, worn details],
[nails, jewellery], [makeup or none].
PHOTOGRAPHY: medium-format, 85 mm for the portrait, 50 mm for full length, soft even
softbox light, soft shadow under the feet. Real skin: visible pores, fine facial hair,
small marks; never airbrushed, waxy or plastic. Fabric with real creases and wear.
Natural colour, restrained saturation. No text, labels, logos or watermark.
```

For **faceless** formats (hands-only, POV, over-the-shoulder), make a smaller sheet of
what *is* on screen: hands (rings, nail state, sleeve cuffs), the desk or room, a pet.
Anything that recurs across clips gets a sheet.

## Step 2 — Reference Images for What Must Stay Faithful

- One image per element that must not drift (product closed, product open, the room).
- **One dedicated close-up per small detail** (an engraved pendant, a label, a dial).
  Without it, small details mutate mid-clip (a double-heart pendant becomes a single
  heart).
- In the prompt, name each reference and say what to keep: "Keep the bear exactly as
  in [IMG1]."
- Mark the sheet as identity-only, or the model may render the grey backdrop or two
  copies of the person: "same face, eyes, skin, hair and sweater as [IMG4] (ignore the
  grey studio backdrop and the several views; it is only her reference)."

Swap `[IMGn]` for the provider's syntax: `@Image1` (Muse, Seedance on some gateways),
`<IMAGE_1>` (Grok), or the order of `reference_images` for tools that take a list.
Check the provider guide.

## Step 3 — The 10-Block Prompt

Write the blocks in this order, as running prose (not labelled fields).

| # | Block | Job | Example wording |
|---|-------|-----|-----------------|
| 1 | Documentary opener | Sets the register for everything after it | "An unguarded fifteen seconds of real life. Candid vertical phone footage, the kind of clip [who] films for their own camera roll, with the specificity and immediacy of a superb fly-on-the-wall documentary." |
| 2 | Place and moment | City, day of week, month, time | "A small Paris flat on a weekday evening in December." |
| 3 | Character | Name, age, "is the person in [IMGn]", outfit, worn details | |
| 4 | Who is filming | The operator, where they sit, that they stay off camera | "Her boyfriend films her from the armchair opposite and stays off camera. Honest handheld footage, one slightly misjudged zoom in." |
| 5 | Product / key object | Every reference, each with "Keep … exactly as in [IMGn]" | |
| 6 | Living set | Ordinary light source, messy objects, the alive line | "Warm overhead ceiling light … Leave the background alive." |
| 7 | Camera flaws + no acting | Operator lag, one focus hunt, banned performance | "Framing responds a fraction late. Autofocus hunts once when … No poses, no presenting to camera, no theatrical acting." |
| 8 | Sound | 3–4 room sounds, then voices | "Live sound: [3–4 sounds]. Intelligible [language] dialogue, two distinct natural voices, [operator]'s closer and louder because they hold the phone, accurate lip sync, no soundtrack or narration. Each quoted line happens once, in order, as if just thought of. Keep the hesitations and breaths. Let one reply start on the tail of a laugh." |
| 9 | Timing | Three beats (0–4 s, 4–9 s, 9–15 s), each a physical action plus one short quoted line; lines unfinished ("Wait…"); end on a spontaneous gesture | "…then pushes his knee off-frame, the phone shakes." |
| 10 | Ending | Stop mid-life, not on a pose; ban post-production | "They carry on as recording stops. Natural motion, ordinary exposure, no slow motion, titles, subtitles, logos or camera interface." |

**What to change per video:** place, character, object, the three lines.
**What not to touch:** blocks 1, 4, 7, 8 and 10 (opener, operator, camera flaws, sound,
ending). They carry the realism.

Dialogue language = whatever is inside the quotes. Write lines in the audience's
language.

### Faceless variant

For channels that never show a face, keep the structure and change who is in front of
the lens:

- **Block 3** becomes the hands / body part / pet / object on screen, locked by its sheet.
- **Block 4** becomes first-person: "filmed one-handed by the person whose hands we see,
  phone held at chest height; their face never enters frame."
- **Block 8**: keep the room sound; the voice is the operator muttering to themselves
  or to someone off-frame, not narration. Narration (TTS) is added later in the edit,
  so ask for "no narration" in the clip and duck the live sound under the VO
  (`creative/sound-design.md`).
- **Block 9**: the beats are actions by the hands ("tears the tape, tips the box, the
  item slides out face-down").

## Reading the Result

Reject and regenerate when any of these show up:

- The subject looks into the lens and "presents".
- Studio-even lighting, bokeh fairy lights, perfect skin, brand-new clothes.
- Music or an announcer voice appears.
- The clip ends on a held pose or a slow-motion beat.
- A referenced detail changed shape or count mid-clip (add a close-up reference).
- The sheet's grey backdrop or a second copy of the character appears (restate the
  identity-only line).

Budget **two to three generations** per clip you actually need. The model is random,
and that is normal, not a prompt failure.

## Limits

- **Small objects stay small.** A detail that must be *read* (engraving, label) needs
  its own close shot, or a composited insert in the edit.
- **Realism does not replace the idea.** The prompt buys believability; the small human
  beat (a tease, a misunderstanding, a laugh) is what holds viewers to the end. Get the
  beat from `creative/storytelling.md` and the hook rules in `creative/short-form.md`.
- **Cost** is clip-length × the provider's per-second price. Report it in the proposal
  like any other generation (the source clip was 15 s at about $0.04/s on fal).

## Disclosure (do not skip)

Footage this realistic can fool viewers. Say it is AI. On YouTube, tick the "altered or
synthetic content" disclosure in Studio for realistic generated people, places or
events; Instagram and TikTok have equivalent AI labels. Undisclosed realistic AI people
also risk YouTube's inauthentic-content monetization rules. Record the disclosure
decision in the `decision_log`. The source creator found that openly saying "this is
AI" is what got people talking.

## Common Pitfalls

- Writing "UGC", "shot on iPhone", "realistic" and stopping there. Those words describe
  a look, not a moment, and give the ad look.
- Letting a prompt enhancer rewrite the sheet or the video prompt.
- Different outfit on the sheet and in the prompt; the model blends them.
- Asking for music "to make it feel real". Real phone clips have no score.
- Long, finished sentences of dialogue. Real people speak in fragments.
- Reusing this register for every shot of a video. Mix it with clean b-roll and graphics
  so the candid moment stands out.
