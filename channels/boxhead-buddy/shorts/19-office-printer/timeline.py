"""The printer only works when he is here: beats from ../../family/scenes7.py (plan.STORIES)."""
import sys
from pathlib import Path

FAM = Path(__file__).resolve().parents[2] / "family"; sys.path.insert(0, str(FAM))
import beats  # noqa: E402

TITLE, SHOTS = "The printer only works when he is here", beats.shots("19-printer")
COVER, CREST, CUT_VOICES = (0, 0.88), 10, True
LUFS = -19.0   # user 2027-01-02: the first mix (-16) felt a little loud
LOWPASS = {"s_jam": 2600, "s_error": 2200, "s_ready": 3500, "s_print": 2600, "s_tick": 3000, "s_clap": 3800}
overlay = beats.office
