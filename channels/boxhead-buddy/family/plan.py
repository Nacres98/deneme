"""The seven day stories. Each video: 4 activities x (mom, dad); the activity types come from the user's study list of 7
references, one per reference and spread evenly (4 different references a video), with our own staging and jokes."""
VIDEOS = {
    "06-shopping-day": ["shop", "cart", "carry", "meal"],
    "07-park-day": ["car", "swing", "see", "fish"],
    "08-beach-day": ["pool", "castle", "bury", "ice"],
    "09-sports-day": ["bike", "hoop", "bat", "goal"],
    "10-after-school": ["report", "sad", "game", "tuck"],
    "11-day-at-home": ["fix", "hide", "clean", "movie"],
    "12-snow-day": ["snow", "brick", "dance", "sleep"],
}
D, LAST = 1.8, 2.2   # seconds; total 14.8 s (every reference is 16.2-17.4 s)


def shots(slug):
    a = VIDEOS[slug]; ids = [f"{x}_{w}" for x in a for w in "md"]
    return [(i, LAST if k == len(ids) - 1 else D) for k, i in enumerate(ids)]
