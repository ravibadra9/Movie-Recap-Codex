# Required checklist for each recap

Use this checklist separately inside each private part directory and inside assembly. Use local time within parts and absolute time for assembly. Complete the whole-story preflight before editing any part. Run python path/to/recap_kit/review_gate.py init to create review.json. Each item starts pending. Record findings in local evidence files. Set each item to pass only after inspecting the actual material. Supply evidence as a relative file path and note as a specific observation with timestamps or measured results. A quick script, transcript or contact sheet cannot certify editorial judgment.

## Before editing
- [ ] P1 Probe the correct full film, duration, tracks, subtitle accuracy and any audio description. Check the opening and ending.
- [ ] P2 Map every narration section to source times. Check identities, speaker and listener by ear and image, location, motive, chronology, ambiguity and callbacks. Resolve contradictions against the film.
- [ ] P3 Check each planned action, prop, reveal and reaction. Distinguish stories told on camera from actions actually shown. Rewrite unsupported details. Check the first three minutes line by line.
- [ ] P4 Review the script as a new viewer. Record the film-specific choice and plan the selected opening under V. For highlights, map each original narration beat to its evidence and what the viewer learns beyond the picture. Check title, names, timing, voice audition, pronunciation, music plan and permissions. Resolve problems before editing.
- [ ] P5 Before recording or cutting, map when the main action starts, each new visual beat and the later payoff. Log repetition risks, cuts and intentional holds in the plan.

## After editing
- [ ] E1 Probe the rendered part or joined review MP4. Decode through the end, verify A/V duration, shot lengths, black frames, unexpected freezes, repeated frames and dropped frames.
- [ ] E2 Inspect cut starts, middles, ends and internal cuts. Check the first three minutes closely for stray frames, credits, wrong characters, text and flashbacks. Check action timing against spoken words.
- [ ] E3 Compare the exported narration to the script, separately from the source fact check. Check joins, voice changes, pauses, clipping, music levels and speaker identity.
- [ ] E4 Record issues, fixes and retests with timestamps. Verify script and timing files against this exact export. Recheck the ending and every changed boundary.
- [ ] E5 Inspect source overlaps and visually similar shots across the entire timeline, including joins. Record time ranges and editorial decisions. Check the opening muted for visible progression. For highlights, log timecodes for the opening voice, added insight and closing hook. Check dialogue and score clarity against narration. Verify the chosen mode, first shot length and trailer-to-intro-to-story timing when applicable.

## Human-style AI review
- [ ] A1 Watch consecutive windows of the exported visuals with the full corresponding audio. Log each window in seconds with start, end and a specific note covering sight and sound. Include the last fraction of a second. Disclose sampling.
- [ ] A2 Judge the story as a first-time viewer. Check who did what, why, emotional pacing, transitions, continuity, suspense and payoff. Revisit doubtful moments at higher temporal resolution.
- [ ] A3 Resolve all findings and rebuild affected parts and repeat the full joined AI review after any edit. Withhold delivery on gaps, uncertainty about required checks or open issues.
- [ ] A4 Record where the viewer sees the story advance, any justified returns or slow beats, and what could be removed. Retest fixes and make sure callbacks still make sense. For highlights, listen without the picture and record the stakes, original insight and unanswered question. Replay with picture and fix redundant description, generic hype or stretches carried by footage alone. Trace any trailer question to its payoff and check the opening with sound for spoilers and misplaced subscribe requests.

Run the checker with pre before editing. After each internal render run bind followed by the media path. Binding a changed export clears E and A checks and windows. Run post before playback, then final before delivery, both followed by the MP4 path. For each issue in issues use a description, status fixed and a retest note. Keep review.json and evidence local. The checker verifies records and file identity. The reviewer must still inspect and assess the content.

## Part workflow
1. In a private job directory create parts.json with the planned count and exact total frame count, e.g. {"count":7,"frames":21000}. Make part-001, part-002 and so on. Split near 120 seconds without cutting words. End the last part at the exact story end. Use the same full timeline for the mix and split at frame boundaries.
2. In each part run the three panels above, in order, with review_gate.py. Use clip.mov with identical H.264 settings, 1080p25, closed GOP, independent first keyframe and 48 kHz PCM s16le (1920 samples per frame). Keep evidence, input versions, fixes and time ranges local. Only approve after actual checks.
3. In assembly run init and verify whole-story pre checks with pre. From the job directory run python path/to/recap_kit/parts.py assemble. This verifies all part records and builds assembly/review.mp4 by copying video and encoding continuous AAC once.
4. In assembly run bind review.mp4, inspect the joined result, run post review.mp4 and perform the full consecutive AI review. Include at least five seconds on both sides of each join where available. Record every seam and verify the ending. Run final review.mp4. On failure archive superseded internal files, correct affected parts, repeat their panels and rebuild the assembly. Repeat joined checks in full. No automatic passes.
5. Only now run python path/to/recap_kit/parts.py finish from the job directory. It checks part and assembly approvals and creates final.mp4 by stream copy. Require successful packet and timing comparison and decode before delivery. Archive failed outputs privately. Never overwrite existing files. Changes to content or encoding require a new review.
