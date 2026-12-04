"""
Design tokens for MedTrack. Every colour is a (light_mode, dark_mode) pair:
CustomTkinter picks the right one automatically when the theme is switched.
Palette = soft sage / teal on warm off-white: low glare, easy on the eyes.
"""

# Surfaces
BG        = ("#F2F6F5", "#192123")   # page background
CARD      = ("#FFFFFF", "#243033")   # cards
ROW_ALT   = ("#F6FAF9", "#202B2D")   # zebra rows
ROW_HOVER = ("#E8F4F2", "#2C3B3E")
ROW_SEL   = ("#D3EEE9", "#2F4A4C")
BORDER    = ("#E0E9E7", "#33444A")

# Sidebar is deep teal in both modes
SIDEBAR       = "#1E4346"
SIDEBAR_HOVER = "#2A5A5D"
SIDEBAR_TEXT  = "#C9E3E0"

# Brand
PRIMARY         = ("#2A9D8F", "#35B2A2")
PRIMARY_HOVER   = ("#23857A", "#2B9C8E")
PRIMARY_SOFT    = ("#DDF1EE", "#294A4A")
SECONDARY       = ("#8FA7AC", "#4D6368")      # neutral buttons (Cancel)
SECONDARY_HOVER = ("#7A9297", "#5E767B")

# Text
TEXT  = ("#22353A", "#E4EDEB")
MUTED = ("#6E8489", "#94A9AD")

# Status colours: strong colour + soft background (used by badges)
DANGER, DANGER_BG = ("#D14A55", "#E9707A"), ("#FBE8EA", "#432A2E")
WARN,   WARN_BG   = ("#C98A1B", "#E9B556"), ("#FCF1DB", "#41362A")
OK,     OK_BG     = ("#3B955A", "#58BB7B"), ("#E2F3E7", "#25392D")
INFO,   INFO_BG   = ("#4684C4", "#6AA0DB"), ("#E3EEF8", "#25364A")
STATUS = {"danger": (DANGER, DANGER_BG), "warn": (WARN, WARN_BG),
          "ok": (OK, OK_BG), "info": (INFO, INFO_BG)}

# Layered "shadow" colours, from outside (almost background) to inside (darkest)
SHADOW = [("#F0F4F3", "#1B2325"), ("#EAF0EF", "#182022"), ("#E3EBE9", "#151C1E")]

# Fonts
FONT      = "Segoe UI"
F_TITLE   = (FONT, 26, "bold")
F_HEADING = (FONT, 17, "bold")
F_BODY    = (FONT, 13)
F_BOLD    = (FONT, 13, "bold")
F_SMALL   = (FONT, 11)
F_BIG     = (FONT, 30, "bold")
F_STAT    = (FONT, 21, "bold")      # numbers inside dashboard cards
F_STAT_TITLE = (FONT, 12)
