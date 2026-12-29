"""Copy to projects/<name>/project.py and fill from the actual film. All times are source seconds.
Never reuse another film's times, names or lines."""

MOVIE = r"<full path to the feature file>"
TRAILER = None                      # optional official trailer file supplied by the creator
OUTPUT = "recap.mp4"

GENRE = 0                           # 0 Romance, 1 Horror, 2 Sci-Fi, 3 Crime thriller, 4 Action, 5 Comedy,
                                    # 6 Fantasy, 7 Survival, 8 Western, 9 Heist, 10 Period drama, 11 Disaster
CHANNEL = "Romance Recap Room"      # or "Horror Recap Room", "Sci-Fi Recap Vault"
MUSIC = "romance"                   # romance, horror, scifi, thriller, comedy, epic
TITLE = "Film Title"
TITLE_HTML = "<span>Film</span><em>Title</em>"
TAGLINE = "A LOVE STORY"
END_QUESTION = "Would you have<br>done the same?"
NETWORK = "ROMANCE  /  SUSPENSE  /  COMMENTARY"
WATERMARK = 0.07                    # fraction cut from the bottom of the source picture

# Highlight narration lines: (sentence, [(source, second), ...]); source "m" film, "t" trailer
HOOK = [
    ("First hook line.", [("m", 100.0), ("m", 110.0)]),
    ("Second hook line.", [("m", 200.0)]),
]

# Opening order. "scene" = film cuts with their own sound, each at most 3 s. "voice" = HOOK line numbers.
# Start with a scene (romance: an intimate, non-explicit moment), never with narration, never one long clip.
OPEN = [
    ("scene", [(300.0, 302.9), (320.0, 322.9)]),
    ("voice", [0]),
    ("scene", [(400.0, 402.9)]),
    ("voice", [1]),
    ("scene", [(500.0, 502.9)]),
]

# Recap rows: (sentence, [(source, second), ...], tag)
# tag: None | "freeze:Name|Role" (character intro, sentence under 3 s, starts "Meet ..." or "This is ...")
#      "ch:CHAPTER ONE|Short title" | "menu" | a PANELS key | "subscribe" (twice, on quiet lines)
STORY = [
    ("Meet Alex, a stranger in town.", [("m", 600.0)], "freeze:Alex|The stranger"),
    ("Then everything changes.", [("m", 620.0), ("m", 630.0)], "ch:CHAPTER ONE|The arrival"),
]

PANELS = {
    # "panel": dict(kicker="THE CLUE", subject="The letter", explain="Why was it never opened?"),
}
FACE_BOXES = {}                     # {held second: (x, y, w, h)} in 1920x1080, after checking --cards output
# STILL = ("m", 300.0)              # picture used behind menu, panels and end screen
# TITLE_SHOT = ("m", 100.0)         # picture under the film title
