"""
Design tokens for MedTrack. Every colour is a (light_mode, dark_mode) pair:
CustomTkinter picks the right one automatically when the theme is switched.
Palette = calm blues: a cool off-white background, a deep navy sidebar and a medium
royal blue for actions. Soft contrast, easy on the eyes; text meets WCAG contrast.
"""

# Surfaces
BG        = ("#F1F5FA", "#121A29")   # page background
CARD      = ("#FFFFFF", "#1B2638")   # cards
ROW_ALT   = ("#F6F9FD", "#172033")   # zebra rows
ROW_HOVER = ("#E7EFFA", "#243249")
ROW_SEL   = ("#D2E3F8", "#2A4268")
BORDER    = ("#DFE7F1", "#2A3950")

# Sidebar is deep navy in both modes
SIDEBAR       = "#132E57"
SIDEBAR_HOVER = "#1F4378"
SIDEBAR_TEXT  = "#C9D9EE"

# Brand
PRIMARY         = ("#2F6FD6", "#3C7DDC")
PRIMARY_HOVER   = ("#2459B3", "#2F68BE")
PRIMARY_SOFT    = ("#DEE9FA", "#213556")
PRIMARY_TEXT    = ("#1F4FA3", "#9CC3F6")      # blue text on PRIMARY_SOFT (table headers, date chip)
SECONDARY       = ("#8A9BB4", "#4A5C77")      # neutral buttons (Cancel)
SECONDARY_HOVER = ("#75879F", "#5A6E8C")

# Text
TEXT  = ("#1D2D44", "#E3EAF4")
MUTED = ("#64748B", "#93A3BC")

# Status colours: strong colour + soft background (used by badges)
DANGER, DANGER_BG = ("#B5303C", "#EE7983"), ("#FBE8EA", "#43242B")
WARN,   WARN_BG   = ("#8F5F06", "#EAB65C"), ("#FCF1DB", "#41362A")
OK,     OK_BG     = ("#237340", "#5CC17E"), ("#E2F3E7", "#22392C")
INFO,   INFO_BG   = ("#14688F", "#6DBFE3"), ("#E1F1F8", "#1F3A48")
STATUS = {"danger": (DANGER, DANGER_BG), "warn": (WARN, WARN_BG),
          "ok": (OK, OK_BG), "info": (INFO, INFO_BG)}

# Layered "shadow" colours, from outside (almost background) to inside (darkest)
SHADOW = [("#EDF2F8", "#0F1623"), ("#E6ECF5", "#0D131F"), ("#DEE6F1", "#0A0F19")]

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
