"""'Campaign Ledger' theme for MarketingROI-PBI: deep-navy header band, the analysis notebooks' palette (analysis/config.json).
Imported by build_report.py before the shared kit names are used.

Colour rules: channels keep one colour everywhere (Okabe-Ito, colourblind-safe: Google blue, Meta orange, TikTok green, Email pink,
Organic grey), the same as the notebook charts. BRAND navy is the single-series colour; ACCENT orange marks the one thing a chart is about.
Good/bad change lines use the RdBu ends (blue up, red down). Magnitudes use ColorBrewer Blues."""

NAVY = "#14304D"          # header band
BRAND = "#1F4E79"         # single-series colour (8.6:1 on white)
ACCENT = "#D55E00"        # highlight (4.0:1 on white: use for marks and bars, not small text)
GOOD, BAD = "#2166AC", "#B2182B"
GREY = "#A9B4BC"          # context
SLATE = "#5E6B73"
INK, MUTED, BG, LINE, WHITE = "#13202E", "#4E5B6B", "#F4F6F9", "#DDE3EA", "#FFFFFF"
SUBTITLE, ROW_ALT = "#C9D6E6", "#F2F5F9"
CH = {"Google": "#0072B2", "Meta": "#E69F00", "TikTok": "#009E73", "Email": "#CC79A7", "Organic": "#7F7F7F"}
FONT = "'Segoe UI', sans-serif"
FONT_BOLD = "'Segoe UI Semibold', 'Segoe UI', sans-serif"
SEQ_MIN, SEQ_MAX = "#EFF3FF", "#2171B5"     # ColorBrewer Blues ends


def apply(kit):
    """Point the shared PBIR kit at this theme (kit TEAL = primary series, AMBER = card accent bars)."""
    kit.set_theme(NAVY=NAVY, TEAL=BRAND, AMBER=ACCENT, CORAL=BAD, SLATE=SLATE, GREEN=GOOD,
                  INK=INK, MUTED=MUTED, BG=BG, LINE=LINE, WHITE=WHITE, FONT=FONT, FONT_BOLD=FONT_BOLD,
                  SUBTITLE=SUBTITLE, ROW_ALT=ROW_ALT, EXTRA_COLORS=list(CH.values()),
                  THEME_NAME="CampaignLedger", THEME_FILE="CampaignLedger.json")
