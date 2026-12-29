# Movie Recap Portable

Current locked format: the Vanthorn kit in [recap_kit/vanthorn](recap_kit/vanthorn/README.md), described in section Z of [RECAP_RULES.md](RECAP_RULES.md). Clone, open the folder in your coding agent and send a film path.

Clone this repository on Windows or Linux and open the cloned folder as the Codex project. Start a chat and send a quoted local film path. Codex reads AGENTS.md first and runs Setup.cmd on Windows or bash setup.sh on Linux. Provide the channel, total duration (or Auto) and opening mode (With highlight or Without highlight). Codex asks for missing choices together. Presets include Romance Recap Room, Horror Recap Room and Sci-Fi Recap Vault. Other channels need their own name and logo. Use the shared 8-second Vanthorn Pictures intro at `recap_kit/branding/production.mp4` once across channels. Place it immediately after the highlight or at 00:00 without one. Set RECAP_CHANNEL explicitly per render process before importing recap_tools. Clear RECAP_LOGO for presets. For a custom channel set RECAP_LOGO to its verified absolute local PNG path. Keep custom assets private under projects/ and preserve the supplied design. Apply section V's silent branded Subscribe prompts in both modes. Use the selected name and matching upper-right logo throughout, including the intro. Apply `disclaimer_vf()` once from frame zero in both modes. The six-second English spoiler and commentary notice runs at 3x for two seconds over the opening. Keep the film, voice and intro at their intended speeds. Keep movies, working files, and exports outside the tracked kit. Use projects/ for each new film.

GitHub write access is only required for publishing rule updates. Install Git and Codex. First setup requires internet access. Set ELEVENCHIME_API_KEY privately in the agent environment for the voice service. Set ELEVENCHIME_VOICE_ID locally for your selected voice. Paid voice generation needs current user authorization. This workflow needs Codex to inspect footage and adapt scripts.

A Git clone can pull rule updates. A downloaded ZIP is a snapshot. Before running a film, Codex checks for updates in a clean clone. Explicitly locked shared rules are published through scoped commits during a Codex session.

The included YuNet face detector is distributed under the MIT license. See [YuNet license](recap_kit/YUNET-LICENSE.txt).

## Thumbnail selection
For every movie, Codex shows four or five numbered original frames with timestamps. Pick one. Only that frame goes to ChatGPT for enhancement. The previews and finished thumbnail stay out of this public repository.

## Linux / Muse quick start

Use a Linux terminal in the VM with a writable, persistent directory. The browser alone cannot run the kit. For a first test use a fresh clone and no private files.

```bash
git clone https://github.com/ravibadra9/Movie-Recap-Codex.git
cd Movie-Recap-Codex
bash setup.sh && .venv/bin/python recap_kit/benchmark.py
```

In an existing clean clone on main use git pull --ff-only instead of cloning again. For a short smoke test append --seconds 5 to the benchmark. The default test loops a graded synthetic clip for 120 seconds at 1080p25, renders branding, checks PCM and AAC timing and decodes the MP4. Its temporary media is cleaned up. No movie, paid voice or external AI is required. The reported speed covers encoding with overlays, excluding AI, transcription, grading the source and final review. Peak child memory is for the largest subprocess, not the entire VM.

Debian 12 / Ubuntu 24.04 with Python 3.11 or 3.12, venv, FFmpeg with drawtext and libx264, ffprobe and fonts-dejavu-core are the target. Setup attempts apt installation for missing system packages with root or passwordless sudo. Otherwise the VM administrator must provide them. For a read-only dependency check use bash setup.sh --check-only. Keep a separate virtual environment per OS.

Linux defaults to a low-memory profile with two x264 threads and one audit worker. Use RECAP_ENCODER=auto, cpu or nvenc. Auto tests actual encoding and falls back to CPU. Set RECAP_LOW_RAM=0 to opt out. Once the movie is available privately on that machine run bash setup.sh "/absolute/path/to/movie.mp4". This probes the source. The agent still needs filesystem access, a shell, audiovisual review tools and separately authorized services for voice and image work. Setup does not launch a one-click recap or transfer your local files.
