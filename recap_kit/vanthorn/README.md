# Vanthorn recap kit

The locked look and renderer. Rules: `RECAP_RULES.md` section Z.

| File | Use |
|---|---|
| `build.py` | renders a project folder |
| `project_template.py` | copy to `projects/<name>/project.py` |
| `transcribe.py` | `python transcribe.py movie.mp4 projects/<name>/stt.json` (faster-whisper medium.en, local) |
| `sheets.py` | timestamped frame sheets for choosing shots |
| `music.py` | original synthesised background beds |
| `design/` | screen designs for 12 genres, three channel logos, studio emblem, fonts |

First use on a new machine:

```
python -m pip install -r requirements.txt
```

Set `ELEVENCHIME_API_KEY` and `ELEVENCHIME_VOICE_ID` privately in the environment. They are never stored in this repository.
FFmpeg and ffprobe must be installed. The browser for the design screens is Edge if present, otherwise Playwright installs Chromium.

Tested state: the Romance look and music were approved on a sample. The other genre looks and music moods exist but have not been approved on a render.

Fonts in `design/assets` are Google Fonts under the SIL Open Font License.
