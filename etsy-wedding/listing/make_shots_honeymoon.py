"""Cropped screenshots of the Honeymoon Planner SAMPLE workbook -> listing/shots_hm/."""
from pathlib import Path

from make_shots import ROOT, render

SRC = ROOT / "output" / "NexaGlobe_Honeymoon_Planner_SAMPLE_DATA.xlsx"
OUT = ROOT / "listing" / "shots_hm"
render("a", {"Start Here": "B2:G23", "Dashboard": "B2:P17", "Trip Budget": "B2:H17", "Bookings": "B2:R17",
             "Itinerary": "B2:I17", "Expenses": "B2:J10", "Packing List": "B2:G32", "Travel Prep": "B2:H24",
             "Honeymoon Fund": "B2:H13"}, src=SRC, out=OUT)
render("b", {"Dashboard": "B19:P33"}, src=SRC, out=OUT)
render("p", {"Dashboard": "B2:G16"}, src=SRC, out=OUT)
