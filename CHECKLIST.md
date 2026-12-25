# Required checklist for each recap

Work inside the private movie directory. Run python path/to/recap_kit/review_gate.py init to create review.json. Each item starts pending. Record findings in local evidence files. Set each item to pass only after inspecting the actual material. Supply evidence as a relative file path and note as a specific observation with timestamps or measured results. A quick script, transcript or contact sheet cannot certify editorial judgment.

## Before editing
- [ ] P1 Probe the correct full film, duration, tracks, subtitle accuracy and any audio description. Check the opening and ending.
- [ ] P2 Map every narration section to source times. Check identities, speaker and listener by ear and image, location, motive, chronology, ambiguity and callbacks. Resolve contradictions against the film.
- [ ] P3 Check each planned action, prop, reveal and reaction. Distinguish stories told on camera from actions actually shown. Rewrite unsupported details. Check the first three minutes line by line.
- [ ] P4 Review the script as a new viewer. Check hook, title, names, timing, voice audition, pronunciation, music plan and permissions. Resolve problems before editing.

## After editing
- [ ] E1 Probe the exported MP4. Decode through the end, verify A/V duration, shot lengths, black frames, unexpected freezes, repeated frames and dropped frames.
- [ ] E2 Inspect cut starts, middles, ends and internal cuts. Check the first three minutes closely for stray frames, credits, wrong characters, text and flashbacks. Check action timing against spoken words.
- [ ] E3 Compare the exported narration to the script, separately from the source fact check. Check joins, voice changes, pauses, clipping, music levels and speaker identity.
- [ ] E4 Record issues, fixes and retests with timestamps. Verify script and timing files against this exact export. Recheck the ending and every changed boundary.

## Human-style AI review
- [ ] A1 Watch consecutive windows of the exported visuals with the full corresponding audio. Log each window in seconds with start, end and a specific note covering sight and sound. Include the last fraction of a second. Disclose sampling.
- [ ] A2 Judge the story as a first-time viewer. Check who did what, why, emotional pacing, transitions, continuity, suspense and payoff. Revisit doubtful moments at higher temporal resolution.
- [ ] A3 Resolve all findings and repeat the export and full AI review after any edit. Withhold delivery on gaps, uncertainty about required checks or open issues.

Run the checker with pre before editing. After export run bind followed by the MP4 path. Binding a changed export clears E and A checks and windows. Run post before playback, then final before delivery, both followed by the MP4 path. For each issue in issues use a description, status fixed and a retest note. Keep review.json and evidence local. The checker verifies records and file identity. The reviewer must still inspect and assess the content.
