"""Colours of the Focal posters: Sixteen Amps navy and brass on paper, with ink black for the stages.

Tokens
  PAGE   sheet background          CARD  tile background        TINT  quiet panel
  INK    body text                 MUTE  secondary text         HEAD  headings
  LINE   hairlines                 MAST  masthead background    MAST_FG  masthead text
  FEAT   feature tile (dark)       FEAT_FG / FEAT_ACC  text and accent on it
  ACC    accent for fills and rules
  LENZ   "Lenz" in the wordmark: _PAGE on light tiles, _MAST on the masthead, _FEAT on dark tiles
  S1..S4 chart series: water heater, refrigerator, ceiling fan, not identified
  RADIUS tile corner radius        BORDER tile outline (or none)
  STAGE  outer colour of the soft backdrop behind 3D renders
"""
NAVY, BRASS, TINT, PAPER, WHITE, QUIET, GREY = "#14213D", "#C9A66B", "#F1EADB", "#F7F5F0", "#FFFFFF", "#68748F", "#8F949E"
INKBLACK = "#0E1014"

T = dict(
    PAGE=PAPER, CARD=WHITE, TINT=TINT, INK=NAVY, MUTE="#535F7A", HEAD=NAVY, LINE="#E4DDCD",
    MAST=NAVY, MAST_FG=PAPER, FEAT=INKBLACK, FEAT_FG="#F4F2EC", FEAT_ACC=BRASS, ACC=BRASS,
    LENZ_PAGE="#8F6B2E", LENZ_MAST=BRASS, LENZ_FEAT=BRASS,
    S1=NAVY, S2=BRASS, S3=QUIET, S4=GREY, STAGE=WHITE, RADIUS="4.5mm", BORDER="none")
