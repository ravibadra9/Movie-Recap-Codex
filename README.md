# Movie Recap Portable

Clone this repository on each Windows PC and open the cloned folder as the Codex project. Start a chat and send a quoted local film path. Codex reads AGENTS.md first and runs Setup.cmd. Provide the channel, total duration (or Auto) and opening mode (With highlight or Without highlight). Codex asks for missing choices together. Presets include Romance Recap Room, Horror Recap Room and Sci-Fi Recap Vault. Other channels need their own name and logo. Use the shared 8-second Vanthorn Pictures intro at `recap_kit/branding/production.mp4` once across channels. Place it immediately after the highlight or at 00:00 without one. Set RECAP_CHANNEL explicitly per render process before importing recap_tools. Clear RECAP_LOGO for presets. For a custom channel set RECAP_LOGO to its verified absolute local PNG path. Keep custom assets private under projects/ and preserve the supplied design. Apply section V's silent branded Subscribe prompts in both modes. Use the selected name and matching upper-right logo throughout, including the intro. Apply `disclaimer_vf()` once from frame zero in both modes. The six-second English spoiler and commentary notice runs at 3x for two seconds over the opening. Keep the film, voice and intro at their intended speeds. Keep movies, working files, and exports outside the tracked kit. Use projects/ for each new film.

GitHub write access is only required for publishing rule updates. Install Git and Codex. First setup uses Python 3.11, FFmpeg, winget when needed, and internet access. Set ELEVENCHIME_API_KEY privately in Windows for the voice service. Set ELEVENCHIME_VOICE_ID locally for your selected voice. Paid voice generation needs current user authorization. This workflow needs Codex to inspect footage and adapt scripts.

A Git clone can pull rule updates. A downloaded ZIP is a snapshot. Before running a film, Codex checks for updates in a clean clone. Explicitly locked shared rules are published through scoped commits during a Codex session.

The included YuNet face detector is distributed under the MIT license. See [YuNet license](recap_kit/YUNET-LICENSE.txt).

## Thumbnail selection
For every movie, Codex shows four or five numbered original frames with timestamps. Pick one. Only that frame goes to ChatGPT for enhancement. The previews and finished thumbnail stay out of this public repository.
