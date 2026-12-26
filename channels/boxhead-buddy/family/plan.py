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


# Stories with their own beat lengths and captions (scenes2.py). (beat, seconds, caption[, clock start, clock end in s])
KP, FM, WK = "If kids were the parents", "Before mom gets home", "When I was a kid"
IN, OUT = "When mom is home", "When mom leaves"
STORIES = {
    "13-kids-are-parents": [("kp_store", 2.6, KP), ("kp_broc", 2.5, KP), ("kp_work", 2.5, KP), ("kp_bed", 2.0, KP), ("kp_game", 2.2, KP), ("kp_end", 2.8, KP)],
    "14-five-minutes": [("mh_bored", 2.2), ("mh_msg", .9), ("mh_up", 1.2), ("mh_table", 1.8), ("mh_floor", 1.8), ("mh_stuff", 1.8), ("mh_gulp", 1.8), ("mh_wall", 1.7), ("mh_window", 1.4), ("mh_leg", 2.0), ("mh_door", 1.0), ("mh_pan", 2.0), ("mh_clean", 1.7), ("mh_nono", 1.8), ("mh_sit", 2.7)],
    "15-mom-leaves": [("ml_dinner_m", 1.6, IN), ("ml_dinner_d", 2.1, OUT), ("ml_book_m", 1.8, IN), ("ml_slide_d", 1.9, OUT), ("ml_night_m", 1.6, IN), ("ml_jump_d", 1.9, OUT), ("ml_end", 3.2, OUT)],
    "16-was-a-kid": [("wk_fridge", 2.7, WK), ("wk_rain", 2.5, WK), ("wk_tiles", 2.6, WK), ("wk_fort", 2.2, WK), ("wk_car", 2.3, WK), ("wk_carry", 2.6, WK)],
}
_old = shots


def shots(slug):
    return [(b[0], b[1]) for b in STORIES[slug]] if slug in STORIES else _old(slug)
