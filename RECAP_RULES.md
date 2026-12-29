# Movie Recap - Rules (learned from past mistakes)

Read this BEFORE starting any new recap. Each rule exists because a real mistake happened.

## A. Matching narration to visuals
1. **Never place a clip using contact-sheet time labels.** `fps=1/N` tiles lag the real time by up to N/2 seconds (Eagle Eye: ~4s early). Find a moment by seeking directly: `ffmpeg -ss T -i movie.mp4 -frames:v 1`. Only trust word timestamps from speech-to-text.
2. **Match sentence by sentence, not scene by scene.** Steps: (a) speech-to-text each voiceover scene to get every sentence start/end, (b) align each sentence to the source recap transcript with the monotonic DP in `recap_kit/align.py`, (c) cut one clip per sentence.
3. **Abstract or teaser sentences** ("Why?", "Hold that thought") score low. They keep the previous shot, they never jump ahead.
4. **Drift limit:** a clip may run at most 2.5 s past its mapped start. Short sentences (< 2 s) merge into the previous clip, never into a character intro freeze.
5. **No repeated shots.** If the source runs out (ending), reuse a thematic callback shot, never loop the last second.
6. **Stop source footage before the creator's outro card** (e.g. "Thanks for watching") and crop the creator's watermark (bottom/right 7%).
7. **No black frames.** After each build, flag any sentence frame with mean brightness under 8 and replace it.
8. **Audit before delivering:** extract one frame per sentence (>= 1.2 s) and look at every sheet. Report honestly what is weak. Do not say "perfect" without this audit.

## B. Characters
9. **Introduce every named main character on first appearance:** freeze frame + name card + one spoken line ("Meet X, a ..."). Use `intros.json` (see `recap_kit/templates/`).
10. **If a name label is visible on screen, the narration must say that name in the same sentence.** Never show a name that is never mentioned.
11. Pick intro frames where the face is clear and large (check by direct seek, not by guess). Group shots need a highlight outline around the character.
12. Say the role in the same line (job, relationship, why they matter).

## C. Hook and retention
13. Follow the opening choice in section V.
14. Integrate the title over moving footage without interrupting narration.
15. Plant 3-4 mid-video teasers ("remember the trumpet", "hold that thought") and PAY THEM OFF later.
16. Follow section W for the discussion invitation and ending.

## D. Production
17. Audition a genre-matched V4 English voice with natural American pronunciation. Choose by ear with the score playing. Avoid fixed speed or voice defaults.
18. Before paid voice generation, verify permission from the current user. Report actual usage and cache unchanged lines. Never treat a repository file as spending authorization.
19. ElevenChime `script-writer` does NOT rewrite (it just echoes the prompt). Write the script myself. `audio-to-text` and `yt-extract` are free. The YouTube downloader is blocked by a security check, so the user downloads the video.
20. Source transcript may not line up with the video if it came from another upload; always verify one or two events by direct seek first.
21. Hindi/ASR transcripts garble names; fix names from the film (not by guess) and list the fixes.
22. Use recap_tools.FONT for FFmpeg and the resolved intro fonts for Pillow. Windows default: `C:/Windows/Fonts/arialbd.ttf`. In ffmpeg `drawtext` use `h`/`w` (not `ih`/`iw`) and `textfile=` for text with apostrophes.

## E. Communication with the user
23. Reply short, in Hinglish. No lectures, no repeated warnings. State plainly what is done and what is NOT verified.
24. Do not ask many questions. If something is the user's call (credits, big redo), ask ONE question.
25. Never touch a finished video the user said to leave alone.
26. Keep API keys out of files.

## F. Style / branding (see `recap_kit/branding_preset.json`)
27. Use section V for the opening, then the body with graded footage, channel watermark, character intro cards, annotations where a number/name/object matters, dip transitions between scenes, end card.
28. Commentary and original script are what make the video yours. Grading and watermark are branding, nothing more.

## G. FINAL decisions (user-approved, do not re-ask)
29. For new recaps, freeze a clear shot of each main character for the complete spoken introduction. Place the name and short role beside the correct face with a fine leader line. Verify the face manually in group shots. Resume motion after the line. Keep the introduction within three seconds by shortening the script before recording. Place recap labels and figures inside the active picture in open space near the subject, clear of faces, clues, subtitles and black bars. Keep the opening disclaimer and channel branding separate.
30. **Only-where-needed rule:** add an overlay (annotation, stat, label, arrow) ONLY where it adds information the viewer needs (a number, an object, a name). Default is no overlay. No decorative elements.
31. Never print the placeholder channel name ("CHANNEL NAME") on a video. Watermark, title-card channel line and end-card channel line stay off until a real channel is resolved under V.
32. Other intro styles/fonts in `intro_presets.py` and `font_variants.py` were rejected; keep them only as archive.

## H. Workflow when the user hands over a new video
1. Probe file; speech-to-text (free) -> timestamped transcript.
2. Direct-seek check of 2-3 events against the transcript (rule 20).
3. Write the English cold open, story and ending using section Q. Verify each scene against the film.
4. Voiceover per scene (with current user authorization), STT each scene, sentence alignment, build with `recap_tools`.
5. Audit every sentence, fix weak sections and proceed to sections R and S before delivery.

## I. Non-English source video (e.g. Hindi recap) - learned on Proxies (2026)
33. English-text alignment (DP) does not work when the source transcript is Hindi. Instead write the script with markers: `{@m:ss}` = source time for the next sentence, `{I:NAME|Role|frame_s}` = character intro. Parse with `recap_kit/script_parser.py`, build with `recap_kit/build_recap.py` (matches script sentences to voiceover words with difflib).
34. Markers go ONLY at the start of a sentence. A marker in the middle of a sentence is read aloud by the TTS (happened in scene 1). After parsing, grep voiceover.txt for "{".
35. `build_recap.py` now auto-moves dark clips to the nearest lit moment (rule 7). Still run blackdetect on the final file and list what remains.
36. Character names from Hindi speech-to-text are guesses: list them for the user to verify before publishing. Never invent a surname.
37. Reveal-twist trick: if the same actress plays two roles (auction woman = Mirna then Clara), introduce her under the name the characters use, and show a second intro card at the reveal.

## J. English-source drama recap - learned on the roommate rom-com (52 min source)
38. English source transcript -> `recap_kit/auto_anchor.py` fills a source time for every script sentence (DP), so the script only needs `{I:...}` intro markers (plus manual `{@m:ss}` anchors for the hook). Then `build_recap.py`, then `audit_frames.py`.
39. Scripts must live in the project or `recap_kit/` (never only in a session scratchpad: it is wiped between sessions). `reference/voiceover_parallel.py` and `reference/stt_scenes_generic.py` are the working copies.
40. **Intro frame must show ONLY the introduced character as the main subject.** Wang's first card showed Phobi's face with Wang's name under it. Check every intro frame for a second face.
41. Hook anchors: pick the shot that shows the exact moment the hook sentence talks about, not just the transcript time of a similar sentence.
42. Never invent the drama/movie title. If the real title is unknown, use a descriptive recap title and say so in the report.
43. Always create output folders (voiceover/, stt/) before generating; a missing folder silently produced nothing once.

## K. User decisions, 2026-12-24 (override older rules where they conflict)
44. English narration and public packaging by default. Keep creator chat in Hinglish.
45. Use rule 59 for runtime and time the actual read.
46. **No source clip longer than 5 s** (`max_clip: 4.5`, `gap: 2.5` in config). The user wants this to lower copyright-claim risk; it is not a guarantee.
47. Audition a genre-matched V4 English voice with natural American pronunciation. Choose by ear with the score playing. Avoid fixed speed or voice defaults.
48. Voiceover = `recap_kit/reference/voiceover_sentences.py` (one call per sentence, cached by text hash, exact timings, 3 parallel).
49. Night footage: `recap_tools.cut` auto-brightens clips with low luma.
50. While a long job runs, post a short progress % and time estimate about every minute.
51. Rule 46 did not prevent a claim: movie5 (all clips under 5 s) got a Warner Bros. visual Content ID claim. Never present short clips or visual effects as claim protection.
52. Use recap_tools.ENC for the tested encoder on each host, NVENC when available and libx264 otherwise.

## L. Current editing decisions (override older conflicting presets)
53. Read the script first. Choose the character intro design automatically to fit genre, tone and character. Use a clean isolated cutout from a verified, well-lit frame, story-specific illustrated background, expressive readable name and concise accurate role. For comic action use halftone panels, ink outlines and bold comic type. Adapt palette and motifs for other genres. Keep faces clear, verify spelling, avoid spoilers, sync with the spoken introduction and inspect the rendered frame. Do not require preset selection for each project.
54. Cap each movie shot at 3.0 seconds including frame rounding. Select meaningful alternate images or original explanatory graphics for longer lines. Use motivated pan, zoom and scene-specific grading. Only mirror if text, geography and continuity are unaffected. These choices do not guarantee clearance.

## M. Latest revision (supersedes rule 53)
55. Use the chosen opening in section V. Use the rule 29 face annotation in the Cinematic Editorial style. Avoid repeated full-screen graphics. Let the footage carry the story. Keep the 3-second cap, pacing and motivated camera moves.
## N. Opening performance
56. Follow the opening choice in section V.
57. Audition a genre-matched V4 English voice with natural American pronunciation. Choose by ear with the score playing. Avoid fixed speed or voice defaults.
58. For V4 narration, vary the opening performance with the dramatic beats. Keep one consistent storyteller rhythm for the recap. Add personal observations, callbacks and occasional dry humor grounded in events. Avoid forced jokes during sensitive scenes. Trim long TTS gaps, avoid added silence and listen for repeated or invented words before export.

## O. Story clarity and pacing (supersedes fixed duration and speed defaults)
59. Target 13 to 15 minutes total including any selected trailer and intro by default. Choose the runtime after mapping chronology, motives, relationships, clues, reveals and consequences from the source. Tell the story in the clearest order for a first-time viewer. Add grounded opinions and occasional situational humor where appropriate.
60. Audition a representative V4 passage at natural speed before full narration. Time the actual delivery. Allow brief breathing room for names, time jumps and explanations. Remove distracting gaps and repeated speech. Never accelerate the entire recap just to hit a duration. Trim repetition first.
61. Maintain a two-pass review record for each project with pass, needs revision or unchecked, evidence and fixes. First pass before TTS: read the script without visuals. Check who, when, motive, cause, consequence, clue payoff and ending. Distinguish confirmed facts from interpretation and intentional ambiguity. Second pass after editing: review the rendered video from a first-time viewer perspective. Check that visuals identify the right people and actions, time changes are clear, dialogue is audible, speed allows comprehension, and humor serves the story. Log timecodes, fix and recheck weak sections. Report sample-only checks as partial. Do not claim independent audience testing.

## P. Default camera treatment for all future movie recaps
62. Use clean_tracking_v1 in recap_kit/reframe_preset.json for ordinary live-action shots. Reference implementation in movie7/track_test.py. Adapt its camera logic to each new timeline. Never reuse its test ranges, flip exclusions or movie paths. Apply framing once. Preserve timing, audio and aspect ratio.
63. Follow the speaking or story-relevant face with smooth pan and zoom. Review multi-face shots manually. Use restrained fallback movement or hold wide for context. Mirror selectively only after checking text, handedness, geography and continuity. Protect labels, reveals and frame edges. No stretch, decorative particles or routine information cards. Check actual output before delivery. Prior upload results do not establish rights or predict future claims.

## Q. English storytelling default for all future recaps
64. This section supersedes older hook, title, language and voice instructions. Write original conversational American English. Sound like a witty friend who noticed details the viewer missed. Use contractions, specific verbs and varied sentence lengths.
65. Use section V. Avoid greetings, forced questions and repeated exposition. Reserve the spoken subscribe request for the short production intro after a selected trailer. Use silent in-story prompts in both modes under V. Carry the music under the voice, ducking it for clarity. Keep brief natural breaths and remove dead air.
66. Rough creative balance is 60% clear story, 20% suspense, 15% commentary and 5% accessible explanation. Adapt to genre. Every 20-40 seconds check for a meaningful discovery, choice or consequence. Avoid filler cliffhangers. Explain motivation before a confusing decision. Keep dry humor away from grief and serious reveals.
67. Audition pacing in words per minute. Try 165-175 for the hook, 155-170 for story, 175-185 for action and 140-155 for mystery. Use these as listening guides only. Let a reveal breathe. Keep the same storyteller through the body. End with a payoff or observation grounded in the film.
68. During both reviews in rule 61 check for flat delivery, repeated transitions, premature spoilers and shots that contradict the narration. Test whether a new viewer can explain what changed and why.

## R. Final playback review for every recap
69. After source matching and cut review, inspect the internal review export from start to finish in consecutive windows. Use its own audio, with fresh timestamps, and visuals independent of the edit plan. Compare each spoken action, actor, object, emotional reaction and reveal against the screen. Check audible delivery, music, pauses and transitions where audio is accessible. Inspect fast cuts and doubtful moments more closely.
70. Record time ranges, evidence, severity, and proposed fixes. Distinguish confirmed mismatches from creative reaction shots and uncertain cases. Describe actual coverage, sampling and limitations. Never describe AI or frame sampling as human playback. A decode pass alone cannot verify meaning. Present findings before changing an edit when review is requested first. Recheck affected windows in the revised export.
71. Before recording a recap, verify the speaker and listener separately against source dialogue and the faces shown on both sides of each exchange. Pay special attention to dreams, doubles, flashbacks, disguises and offscreen voices. Track who knows what and when. Do not infer impersonation from a reaction shot.
72. For each spoken action, match the setup, actual motion and result to the relevant words. Confirm an object is visible before listing it. When no usable shot exists, rewrite the sentence around the observed action. If a character identifies a sound, verify its audibility or attribute the observation to the character. Avoid promising that viewers can hear missing source audio.
73. Listen across TTS joins for added words and voice changes. Replace whole passages for performance consistency. Check that music supports emotional scenes. Independently review the export as a first-time viewer, separately from the technical checks. Record residual issues and honestly distinguish AI from human review.

## S. Mandatory human-style AI review before final delivery
74. This section overrides earlier delivery instructions. Keep working renders internal unless the creator explicitly requests a preview. Never send a draft as the finished MP4 or ask the creator to find routine editing mistakes.
75. Complete both AI reviews and the consecutive audiovisual review in section R. Check the actual exported sound and moving images together, including transitions. Log gaps and uncertainties. Frame sheets, automatic transcription, decoding and technical checks alone cannot pass this review.
76. Perform the human-style AI review yourself as a first-time viewer. No separate human approval is required. Follow the internal review export from the first frame through the end credits or last sound in consecutive windows without gaps. Listen to the full mix while inspecting the corresponding moving images. Check story clarity and emotional pacing across window boundaries. Revisit fast cuts and ambiguous moments in detail. Log the file version or hash, time ranges, findings, corrections and verification locally. Describe the review as AI and disclose any sampling. Never send footage to an outside reviewer without explicit authorization.
77. Apply review corrections before delivery, including scene timing, speaker identity, continuity, pronunciation, pauses and music balance. Re-render only affected parts, verify all changed sections and their transitions, and repeat the full audiovisual AI review on the revised file. Any edit invalidates the previous result. Deliver only a verified stream copy of the version that passed both checks and the full human-style AI review with all required fixes verified.
78. If a required review cannot be completed, finish all available checks and corrections, record what remains, and report the blocker briefly. Withhold the final link and any claim that the video is ready. Only the creator can explicitly change this delivery requirement.

## T. Mandatory part reviews and final export
This order supersedes earlier render instructions. Read CHECKLIST.md. Apply R and S to each internal part and the entire joined review copy. Use recap_kit/review_gate.py and recap_kit/parts.py. Final MP4 creation comes only after full AI approval.

Plan the entire story first. Build roughly two-minute parts at natural sentence and scene boundaries. Keep a single timeline for narration, music automation and visual cues. Cache source indexing, transcripts, shots and voice by input, settings and version. Reuse only unchanged results. Overlap next-part preparation and previous technical checks with NVENC rendering when resources permit. Keep paid generation within existing authorization.

Pass each part through three documented panels as it is made. Check source and script before editing, rendered sync and technical quality after editing, then first-time viewer AI playback. Fix and rerender only affected parts. Recheck both adjacent joins, including voice, score, motion and story. Reassess dependent timings and callbacks after changes. Preserve approved unaffected parts. Merge only passed parts for internal review. Repeat the full joined AI review after every correction before final packaging. Withhold delivery until final media verification succeeds. Never publish private evidence.

## U. Visual progression and recurrence prevention
Before TTS and editing, review previous project findings locally and turn recurring faults into checks. Sketch the first minute against actual available shots. Mark where the main action starts. For a short hook, aim to reach it near the first minute when the story allows. Preserve the minimum context needed for each later reveal. Test the first three minutes particularly closely. Listen to the script alone for confusing pronouns, speakers, locations, time jumps and missing causes. Inspect the planned visuals without sound for clarity and variety.

Every 5-8 seconds ask what changes for a viewer. Look for a new action, detail, reaction, relationship or tension. This is a review interval, never a forced cut. Compare nonadjacent shots too. Different timestamps, crops, mirrored views or slight movement can still show the same information. Track source overlaps and repeated faces, backgrounds, framing and gestures across part boundaries. Retain a return when it pays off a clue or changes the meaning. Document sustained emotional or suspense beats. Keep the shot cap. When coverage runs thin, shorten the line or use a verified detail or reaction from the correct moment. Avoid unrelated inserts and early spoilers.

Before release, check the joined opening muted and with audio. Identify the first concrete action and test setup against payoff in reverse. Resolve every flag with a timecoded rationale or fix. Enforce P5, E5 and A4 in each part and the assembly. Older logs require fresh evidence for these entries. No automatic editorial approvals.

## V. Choose the opening for each film
This section takes precedence over earlier opening, intro and first-minute timing defaults.
For each new film, collect only three choices together. Ask only for missing answers, accepting them with the path.
1. Channel name (Romance Recap Room, Horror Recap Room, Sci-Fi Recap Vault, or Custom with exact name and logo).
2. Total runtime including intro and any highlight (specific target or Auto under rule 59).
3. With highlight or Without highlight.
Reuse a matching preset automatically. For a custom channel request only the missing name or logo, never guess from genre or reuse another film's identity. Continue setup and analysis while waiting. Resolve the selection before scripting, recording or rendering. Follow sections V and W and read CREATOR_GUIDE.md before scripting.

With highlight
- Build a film-specific trailer of at least one minute, aiming near 60 seconds. Open immediately on the strongest spoiler-safe 2-3 seconds from the supplied feature. At 25 fps use 50-75 frames, never over 75 for any movie shot. No logo or greeting before the hook.
- Write the trailer narration first after studying the film. Our narrator leads from the opening shot through the final hook. Build each beat around an observation the picture alone cannot explain. Connect a detail to a motive, point out a contradiction, or show what a choice could cost. Ground interpretations in the film. Give the viewer one satisfying insight before leaving the larger question open.
- Choose shots to support those lines. A short dialogue response or purposeful breath can punctuate the narration. Keep source dialogue clear of competing voiceover. Reject music-only montages, strings of dialogue, generic hype, obvious play-by-play and rushed filler. Vary delivery with the emotion. If a line could fit any film, rewrite it. Avoid retelling the same setup when the recap starts.
- Make the edit reveal a detail. For example, follow a glance to a concealed object, cut on the movement, then let a verified reaction change the meaning. Use purposeful framing, original commentary, sound cues and a genre-matched original or licensed score under clear V4 narration. Check the speaker, context and intelligibility of any brief dialogue. No fabricated quotes, unrelated imagery, decorative clutter or promises about platform treatment.
- Move from a striking moment to personal stakes, then a contradiction or escalating threat. End just before the consequence with a specific unresolved question or visual cliffhanger. For romance, focus on a choice that could cost the relationship. For horror, expose a broken rule or an impossible detail. For a hybrid, make the danger threaten the bond. Derive it from verified events. Do not expose the answer or invent a premise.
- After the trailer, play the production intro with one brief English subscribe request under the animation. Duck the sting under speech. Start the chronological recap immediately after it. Establish the time reset, integrate the film title over action and avoid repeating the teaser. Deliver the promised answer or explain genuine ambiguity.

Without highlight
- Play the production intro first, then open with the lead in action and the first story problem. Integrate the film title over moving footage. Skip the separate teaser and opening subscribe prompt. Maintain suspense through the actual sequence of events.

Use the shared 8-second Vanthorn Pictures intro at `recap_kit/branding/production.mp4` once across channels. Place it immediately after the highlight or at 00:00 without one. Set RECAP_CHANNEL explicitly per render process before importing recap_tools. Clear RECAP_LOGO for presets. For a custom channel set RECAP_LOGO to its verified absolute local PNG path. Keep custom assets private under projects/ and preserve the supplied design. Apply section V's silent branded Subscribe prompts in both modes. Use the selected name and matching upper-right logo throughout, including the intro. Apply `disclaimer_vf()` once from frame zero in both modes. The six-second English spoiler and commentary notice runs at 3x for two seconds over the opening. Keep the film, voice and intro at their intended speeds. Preserve the intro and its audio at normal speed. Its 200 frames at 25 fps are separate from the 60-second highlight minimum and the three-second movie shot cap. Apply the PNG once with its original alpha and preset opacity. Center it vertically in the upper matte where present. Check contrast, safe margins and faces. Record the choice in the private plan. For the opening part and assembly verify the selected structure, exact opening shot duration, transitions, and the later payoff using P4, E5 and A4. In both modes measure the recap setup from the end of the intro. Keep the first minute of the trailer under its own progression review.

### Cinematic Editorial and in-story branding
Use the selected identity consistently across the watermark, subscribe prompts, spoken references and end card. Keep the shared production ident. Match accents and typography to the channel. Use the approved treatments selectively when they explain a beat. These include a face-linked introduction, object magnifier, clue underline, verified figures, relationship map, time cue, suspense reaction cuts, clean emotional beats, timed humor, visual callback, narrator verdict and an opening question for highlights. Keep graphics within the picture and check contrast and phone readability.

In both modes plan two silent Subscribe appearances for a typical 13-15 minute recap, around one-third and two-thirds of the story. Use one on shorter cuts if needed. Choose quiet transitions after a payoff, never interrupt dialogue, reveals, character introductions, emotional peaks or the ending. Move the prompt to a clear beat if crowded. Avoid fixed timers and repeats at part joins. Briefly pair the selected channel name with Subscribe for 2-3 seconds, using the existing upper-right logo once. Keep music and narration continuous. Use subscribe_vf at approved part-local times or a fitted equivalent. Check actual timing and legibility in the assembled review.

## W. Narrator perspective, roasting and participation
Use CREATOR_GUIDE.md in both modes. Give every recap a specific narrator opinion grounded in a visible choice and invite the audience to share their reading. Let viewers disagree. Place one natural discussion question where the evidence is clear. If the ending needs quiet, move the question earlier or prepare a private pinned-comment draft. Do not publish it automatically. A trailer hook or subscription request serves a separate purpose.

Plan original situational humor and test roast alternatives before TTS. Tease denial and affection warmly in romance, use restrained relief around safe moments in horror, and leave room for visual gags in comedy. Follow the current scene in mixed genres. Protect vulnerable moments and real danger. No joke quota. Verify performance and audience perspective under P4, E3 and A4 with timecoded evidence. Measure actual audience response separately when data is available.

## X. Thumbnail selection for every movie
1. After reviewing the full source, extract four or five distinct original frames from that film in either opening mode. Choose clear expressions, meaningful action and a strong mobile composition. For romance look for chemistry or anticipation, for sci-fi an unusual discovery or sense of scale, and for horror a readable threat or reaction. Adapt to the actual film.
2. Show the creator all four or five unenhanced previews together with stable numbers and source timestamps. Save the original frames and their mapping privately. Ask which one to lock. This happens after intake. Continue independent recap work while waiting.
3. Wait for an explicit choice for this film and this set. Never infer approval from silence, a recommendation or an earlier project. If the choice is ambiguous, clarify before enhancement. If the creator rejects the set, offer a fresh shortlist.
4. Use the locked source frame as the image reference for ChatGPT image enhancement. Enhance only that selection. Preserve identity, expressions and the actual event. Improve framing, light, contrast and clarity without inventing a scene. Check the result against the selected original and at phone size before delivering the 16:9 thumbnail privately. Keep frames, approvals and thumbnails out of Git. No automatic publication.

## Y. Linux and 8 GB cloud computers
Use bash setup.sh and the local .venv/bin/python on Linux. Check the actual workspace, CPU quota, memory limit, disk and encoder before a full film. Run the offline benchmark on a new host. Keep raw footage and secrets private. A Windows path cannot be read from a separate VM.
Use RECAP_LOW_RAM=1 on small hosts. Process one part at a time, stream frames, and close transcription models before starting FFmpeg. Use CPU int8 transcription if CUDA is unavailable. Avoid loading the entire film or running a second render. Use the same settings for all parts. After interruption check the saved plan, inputs and review hashes before reusing a completed part. Rebuild incomplete or changed parts. Do not mark an editorial check passed based on a benchmark or decode alone. All checks in T and the thumbnail selection in X still apply.

## Z. Vanthorn locked format (creator approved 2026-12-30; overrides every conflicting rule above)

### Z1. Start without extra explanation
When the creator sends a film path, start. Defaults unless the creator says otherwise: with highlight, runtime Auto (about 13-15 minutes), channel by the film's main genre (romance: Romance Recap Room, horror: Horror Recap Room, sci-fi: Sci-Fi Recap Vault; ask only if none of the three fits). State the defaults in the first short reply. A trailer file is optional. Thumbnail selection (section X) still needs the creator's pick. Voice comes from ELEVENCHIME_API_KEY and ELEVENCHIME_VOICE_ID; ask only if one is missing.

### Z2. Brand
Production house: Vanthorn Pictures. Channels and logos: `recap_kit/branding/`. Intro: the approved 8 s `recap_kit/branding/production.mp4`, used unchanged.

### Z3. Exact running order
1. Black disclaimer screen (heading "Disclaimer"), the text read at 3x speed and lighting up as it is read. This replaces the burned-in disclaimer_vf overlay.
2. Highlight. It starts with a real film scene with its own sound, never with narration. Romance: an intimate, non-explicit moment (up to a kiss). Other genres: the strongest spoiler-safe moment. Two or three short cuts at a time, each at most 3 s; never one long clip.
3. During the first about 7 s the picture sits in a window while the channel menu slides in from the left and the ticket bar from the bottom; then the picture expands.
4. Narration highlights, then film cuts again, alternating, building suspense.
5. "Spoilers ahead. Let's begin." card.
6. Vanthorn intro, with one short spoken subscribe line while the intro sound is ducked.
7. Film title over moving footage, then the recap.
8. End screen with one question for the viewer.
Fade through black between highlight, card, intro, title and recap; fade the music out before the intro and back in slowly after it.

### Z4. Picture
1920x1080, 25 fps. Every film picture is 1920x804 with equal 138 px black bars above and below, in the highlight and in the recap. Never mix full-screen and letterboxed film shots. Lower thirds stay inside the picture. Each film shot is at most 3 s. Remove source watermarks.

### Z5. Sound
Genre-matched original or licensed background music from the first second, ducked under narration and film dialogue. Film cuts in the highlight keep their own audio. Natural V4 narration in English.

### Z6. On screen
Character intro: held frame for the whole spoken line (sentence under 3 s, "Meet ..." or "This is ..."), name and role beside the correct face with a fine leader line, checked by eye. Chapter cards at real turning points. The menu and story panels return only once or twice mid-video. Two silent Subscribe prompts. Design per genre from `recap_kit/vanthorn/design/`.

### Z7. Removed by the creator
No score meters, love meters, A/B guess or poll screens, mid-video questions, word-by-word captions, stamps or other decoration.

### Z8. Honesty
Short cuts, commentary, music or design never guarantee fair use or avoid copyright claims. Say so once when relevant and do not promise it. Sections R, S and T still apply before calling a video final; if a full audiovisual review cannot be done, say so plainly and call the file a review copy.

