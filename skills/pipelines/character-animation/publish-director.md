# Publish Director - Character Animation Pipeline

## Goal

Package the final character-animation deliverable with honest metadata and a
strong character-forward thumbnail concept.

## Requirements

- Mention the actual visual treatment: local rigged character animation,
  procedural effects, Remotion/HyperFrames render, or mixed.
- Pick a poster frame where the main character's emotion is readable.
- If the output is a sample, label it as a sample.
- If the final is inspired by a reference, describe the inspiration without
  claiming duplication.

## Output

Produce `publish_log` with:

- final video path,
- thumbnail/poster-frame notes,
- title ideas,
- description,
- platform-specific export notes,
- limitations or follow-up recommendations.

## YouTube Monetization Check (Binding when the target is YouTube)

If the video is going to a YouTube channel that is in, or applying to, the YouTube Partner Program, read `skills/meta/youtube-monetization-guardrails.md` and run its Pre-Publish Checklist before presenting the export. Record the result as `publish_log.metadata.monetization_check`, and always state whether YouTube Studio's "AI use" setting must be Yes or No. A `fail` blocks the export: name the blocking guardrail and send the run back to the stage that owns the fix.

---

## Gate Reminder (Binding)

This stage gates on human approval (`human_approval_default: true`). After review passes:
checkpoint with `status="awaiting_human"`, present the summary (the Backlot board renders
the artifact), and **END YOUR TURN**. Do not start the next stage in the same response.
Approval is per-gate — an earlier "go ahead" does not cover this gate.
