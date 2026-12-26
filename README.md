# Movie Recap Portable

Clone this repository on each Windows PC and open the cloned folder as the Codex project. Start a chat and send a quoted local film path. Codex reads AGENTS.md first and runs Setup.cmd. Choose With highlight (trailer, channel intro and subscribe request, then recap) or Without highlight (production intro then recap). Include the choice with the path or Codex will ask. Use the shared 8-second Vanthorn Pictures intro at `recap_kit/branding/production.mp4` once across channels. Place it immediately after the highlight or at 00:00 without one. Use the Romance Recap Room logo from `recap_kit/branding_preset.json` in the upper right throughout, including the intro. If another channel is explicitly named, use its own verified logo while retaining the shared production intro. Keep movies, working files, and exports outside the tracked kit. Use projects/ for each new film.

GitHub write access is only required for publishing rule updates. Install Git and Codex. First setup uses Python 3.11, FFmpeg, winget when needed, and internet access. Set ELEVENCHIME_API_KEY privately in Windows for the voice service. Set ELEVENCHIME_VOICE_ID locally for your selected voice. Paid voice generation needs current user authorization. This workflow needs Codex to inspect footage and adapt scripts.

A Git clone can pull rule updates. A downloaded ZIP is a snapshot. Before running a film, Codex checks for updates in a clean clone. Explicitly locked shared rules are published through scoped commits during a Codex session.

The included YuNet face detector is distributed under the MIT license. See [YuNet license](recap_kit/YUNET-LICENSE.txt).
