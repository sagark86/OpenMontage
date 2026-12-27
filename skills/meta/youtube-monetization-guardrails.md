# YouTube Monetization Guardrails — Meta Skill

## When to Use

Read this skill whenever a video is meant for a YouTube channel that is in, or wants to join, the YouTube Partner Program (YPP). That covers long-form, Shorts and faceless channels, and any brief whose `target_platform` or output profile is `youtube`, `youtube_shorts` or similar. Use it at three points:

1. **Idea / proposal stage**: before you pitch concepts. Most monetization problems are decided here, not in the edit.
2. **Asset and edit stages**: when you pick footage, music and AI-generated media.
3. **Publish stage**: run the pre-publish checklist below and record the result before `export_bundle` output is presented.

A video can be fine on its own and still hurt the channel. YouTube reviews the **whole channel** (main theme, most-viewed and newest videos, titles, thumbnails, descriptions, About section), so these rules also look at the series, not only the episode.

The rules below translate YouTube's own policies into production rules. They are guardrails, not legal advice. When a rule and the live policy disagree, the live policy wins: re-check the sources if the "last checked" date is more than about three months old.

## Sources (last checked 2026-12-20)

| Policy | Link | What it decides |
|---|---|---|
| YouTube channel monetization policies | https://support.google.com/youtube/answer/1311392 | Whether the channel can stay in YPP. Inauthentic content (renamed from "repetitious content" on 2025-07-15), reused content, AI personas, creator integrity |
| Shorts monetization policies | https://support.google.com/youtube/answer/12504220 | Which Shorts can share revenue, music share, view thresholds |
| Disclosing altered or synthetic content | https://support.google.com/youtube/answer/14328491 | When the "AI use" disclosure must be set to Yes |
| Advertiser-friendly content guidelines | https://support.google.com/youtube/answer/6162278 | Whether a single video gets full, limited or no ads |
| Community Guidelines | https://support.google.com/youtube/answer/9288567 | Content that is removed outright; applies to every video |

## The Seven Guardrails

Each guardrail lists the policy risk, what to do, and what blocks publishing. A **BLOCK** means stop and fix, or ask the user, before you export. A **WARN** means tell the user and record it.

### G1. Authentic, not mass-produced (inauthentic content policy)

YouTube does not monetize content that "looks template-made", repeats the same scenario with the same outcome, is an image slideshow or scrolling text with little value, or is "AI-generated content made with generic or unoriginal templates". A fixed intro, outro or look is fine **if the main content varies** and each episode has a distinct focus.

Do:
- Give every episode its own question, angle and payoff. Say it in one line in the concept's `why_this_works` (the proposal schema has no separate field), and carry it into the checklist as `what_is_new_here`. If you cannot write that line, the idea is not ready.
- Before proposing, read the briefs of the channel's last 10 episodes under `projects/` (same series). The new episode must differ in at least two of: topic, story structure, visual approach, hook type.
- Keep a human-made creative layer: an original script with a point of view, deliberate shot choices, an edit that serves the story. A fixed style playbook is fine; a fixed script template with swapped nouns is not.
- Use motion. Follow the reviewer's Slideshow Risk Review: still images need camera moves, cuts on meaning, and narration that adds value.

BLOCK: the script is the previous episode's script with the subject swapped; the video is still images or scrolling text with little narration value; the batch plan produces many near-identical videos per day.

### G2. Transform anything you reuse (reused content policy)

Repurposing content that is "already on YouTube or another online source" without significant original commentary or substantive changes is not monetizable, **even with the owner's permission**. This is separate from copyright: a licensed clip can still fail it.

Do:
- Stock footage (Pexels, Pixabay, licensed libraries) is raw material, not the content. Your narration, structure and edit must be the main value; a viewer should see a "meaningful difference" from the sources.
- Clip-factory and podcast-repurpose runs are allowed only on **footage the user owns or has rights to** (their own podcast, stream or long-form video). Clipping other creators' videos, movies, TV or sports without commentary is not allowed.
- Reaction, review and commentary formats must comment on the source throughout, not only in an intro.

BLOCK: compilations of other people's clips with little narrative; reposts of social videos; song collections; music changed only in pitch or speed; clips from films or TV with no added commentary (also ineligible as Shorts).

### G3. Disclose realistic AI content (altered or synthetic content policy)

YouTube requires the "AI use" setting in YouTube Studio (upload flow, Attributes section) to be **Yes** when content seems realistic and was AI-generated or altered: a real person appearing to say or do something they did not, altered footage of a real event or place, a realistic scene that never happened, or AI music that is the focus of the video. Not required: clearly unrealistic or animated content, and minor edits (colour, captions, upscaling, beauty filters, idea generation, cloning your own voice for narration). Disclosing does not reduce reach or earnings; repeatedly failing to disclose can lead to removal or YPP suspension.

Do:
- Track every AI-generated visual or audio asset in the `asset_manifest` (tool and provider are already recorded there).
- At publish, decide `ai_disclosure_required` from the list above and write it into the export metadata, so the user sets the Studio toggle correctly when uploading.
- Never generate a real, identifiable person (public figure or private individual) saying or doing something they did not, unless it is the user's own likeness with their consent.

BLOCK: realistic AI content with `ai_disclosure_required` not decided. Realistic fake disasters, fake news events or fake celebrity deaths are blocked outright (unsatisfying content policy and Community Guidelines).

### G4. No fake experts on sensitive topics (AI persona policy)

Channels that use AI personas presenting as **human experts** on health, legal, financial or political topics cannot monetize (examples: AI "doctors", AI financial advisors).

Do:
- A faceless narrator is fine. A narrator that claims credentials ("As a doctor, I...") is not, unless that is literally true of the user.
- On these topics, cite real sources on screen or in the description, and add "not medical/financial/legal advice" where it fits.
- Avatar-spokesperson and talking-head-gen outputs must not be framed as a real professional on these topics.

BLOCK: an AI avatar or AI voice presented as a human expert on health, legal, financial or political subjects.

### G5. Made for viewers, not to game views (unsatisfying content, creator integrity)

YouTube removes monetization for shock-for-views, emotional manipulation, interchangeable formats, stitched-together unrelated AI clips, repeated disturbing themes without a story, and anything that inflates views, likes or watch time artificially.

Do:
- The title and thumbnail must match what the video delivers. Strong hooks are fine; promises the video does not keep are not.
- No fake countdowns, fake "part 2" teases, bait-and-switch thumbnails, or engagement bait ("comment 1 if...") as the main content.
- Never plan or suggest buying views, subscribers, likes or comments, view-swap groups, or uploading to new channels to dodge a restriction.

BLOCK: misleading title or thumbnail; stitched unrelated AI clips with no narrative; any plan to inflate metrics.

### G6. Advertiser-friendly by default

A video can be monetized yet get limited ads (yellow icon). Default to content that earns full ads unless the user chooses otherwise.

Do:
- Check the script, on-screen text, title and thumbnail against the advertiser-friendly categories: inappropriate language (strong profanity, especially in the first seconds or the title), violence and gore, adult content, shocking content, harmful or dangerous acts, hateful content, recreational drugs, firearms, controversial issues, sensitive events, dishonest behaviour, and adult themes in family content.
- On sensitive subjects (true crime, war, tragedy), keep it factual and educational and keep graphic material out of the first seconds and the thumbnail.
- Kids-directed content ("made for kids") must follow YouTube's kids quality principles: no heavy promotion, no encouraging bad behaviour, not deceptively educational, not sensational, no strange use of children's characters.

WARN: any category above is present. Tell the user it will likely get limited ads and offer a safer version.

### G7. Clean rights on every asset (copyright, Content ID, Shorts music)

Do:
- Every asset needs provenance (provider, URL, license) in the `asset_manifest`. No asset without a license that allows commercial use on YouTube.
- Music: prefer the user's `music_library`, royalty-free sources with a commercial license, or generated music the provider licenses for commercial use. In Shorts, a track from YouTube's music partners takes a share of that Short's revenue; Shorts over one minute that contain claimed content are blocked from monetization.
- Fonts, logos and brand marks must be licensed or the user's own. No movie, TV, game or sports footage unless the user holds the rights.
- Narration voices must come from a TTS provider whose terms allow commercial use, or be the user's own voice.

BLOCK: an asset with unknown provenance or a license that forbids commercial use; copyrighted music or footage without rights.

## Pre-Publish Checklist

Run this at the publish stage, after `final_review` passes and before you present the export. Record the result as `publish_log.metadata.monetization_check` (the `metadata` object on `publish_log` is free-form, so no schema change is needed). Pipelines without a publish stage record it as `final_review.metadata.monetization_check`. Show the `upload_instructions` to the user in the stage summary. Never put them in the public description.

```json
{
  "monetization_check": {
    "policy_checked": "2026-12-20",
    "status": "pass",
    "channel_monetized": true,
    "what_is_new_here": "First episode to explain the topic through a single case study instead of a list.",
    "checks": {
      "G1_authentic": { "result": "pass", "note": "Differs from the last 10 episodes in topic and structure." },
      "G2_transformed": { "result": "pass", "note": "Stock footage only; original narration carries the video." },
      "G3_ai_disclosure": { "result": "pass", "ai_disclosure_required": true, "note": "Realistic AI shots of a real city in scenes 3 and 5." },
      "G4_no_fake_expert": { "result": "pass", "note": "Not a sensitive topic." },
      "G5_not_gaming": { "result": "pass", "note": "Title and thumbnail match the payoff at 0:38." },
      "G6_ad_friendly": { "result": "warn", "note": "Mentions a shooting in the history section; kept factual, nothing graphic." },
      "G7_rights": { "result": "pass", "note": "All assets in asset_manifest with commercial licenses." }
    },
    "upload_instructions": [
      "Set 'AI use' to Yes in YouTube Studio > Attributes."
    ]
  }
}
```

Rules for the checklist:
- `status` is `fail` if any check is `block`, `warn` if any check is `warn`, otherwise `pass`.
- On `fail`: do not present the export as ready. Name the blocking check, propose the fix, and send the run back to the stage that owns it (proposal or script for G1, G4, G5; assets for G2, G3, G7; edit for G5, G6).
- On `warn`: present the export, and say plainly what the warning means for ads or reach.
- `upload_instructions` always says what to set for "AI use" (Yes or No), so the user can copy it into YouTube Studio.
- Do not claim the video "will be monetized". YouTube decides that; the check only lowers the risk.

## Channel-Level Notes for Faceless Channels

- YouTube looks at the channel as a whole. A run of near-identical uploads can get a whole channel rejected from YPP even when each video passes alone. Prefer fewer, more distinct videos over volume.
- Shorts revenue requires YPP plus the Shorts Monetization Module; only engaged views from the date the module is accepted count, and the view thresholds change over time (see the Shorts source above).
- Instagram and other platforms have their own originality rules; reposting the same file to several platforms is fine, but reposting other people's content is not, on any platform.

## Common Pitfalls

- **Treating licensed as original.** A clip you are allowed to use can still fail the reused content policy. Licence answers copyright, not originality.
- **Template creep in batches.** Batch runs drift toward one script shape. Compare each new script to the last few, not only to the brief.
- **Forgetting the disclosure toggle.** It is set by hand at upload. If the export does not say Yes or No, the user will guess.
- **Credentials in narration.** A line like "as a financial expert" turns a fine faceless video into an AI persona problem.
- **Fixing it in the edit.** Most failures (G1, G2, G4) are idea-stage problems. Catch them at proposal, where they are cheap to fix.
