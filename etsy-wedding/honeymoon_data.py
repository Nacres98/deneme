"""Fictional sample honeymoon for "Maya & Jordan" (Italy, June 2027). Starter lists are used in BOTH files."""
from datetime import date

P1, P2 = "Maya", "Jordan"
DESTINATION = "Rome · Amalfi Coast · Naples, Italy"
DEPART, RETURN = date(2027, 6, 7), date(2027, 6, 17)
REPORT = date(2027, 4, 24)
BUDGET = 9000
HOME = "USD"
RATES = [("EUR", 0.92)]  # 1 USD = 0.92 EUR (sample rate, user should update)

CATEGORIES = ["Flights", "Accommodation", "Local transport", "Activities & tours", "Food & drink",
              "Shopping & souvenirs", "Spa & treats", "Insurance & fees", "Other"]
PLANNED = [2200, 3200, 500, 900, 1300, 300, 300, 200, 100]

# type, category, name, confirmation, start, end, location, cost, currency, paid?, amount paid, due, free cancel until, notes
BOOKINGS = [
    ("Flight", "Flights", "Round-trip flights, 2 people", "SKY4821", date(2027, 6, 7), date(2027, 6, 17), "JFK → FCO / NAP → JFK", 1850, "USD", "Yes", None, None, None, "Seats 21A/B"),
    ("Hotel", "Accommodation", "Hotel Via Antica (3 nights)", "VA-55120", date(2027, 6, 8), date(2027, 6, 11), "Rome", 780, "EUR", "Partly", 200, date(2027, 6, 1), date(2027, 5, 25), "Honeymoon note added"),
    ("Train", "Local transport", "High-speed train Rome → Naples", "TR-88341", date(2027, 6, 11), None, "Roma Termini", 98, "EUR", "Yes", None, None, None, ""),
    ("Car / transfer", "Local transport", "Private transfer Naples → Positano", "", date(2027, 6, 11), None, "Naples", 140, "EUR", "No", None, date(2027, 6, 1), date(2027, 6, 4), "Driver meets at platform"),
    ("Hotel", "Accommodation", "Casa Limone, Positano (5 nights)", "CL-2027-118", date(2027, 6, 11), date(2027, 6, 16), "Positano", 2150, "EUR", "Partly", 600, date(2027, 5, 8), date(2027, 5, 1), "Sea-view room"),
    ("Tour", "Activities & tours", "Vatican early-entry tour", "VT-77810", date(2027, 6, 9), None, "Rome", 160, "EUR", "Yes", None, None, None, ""),
    ("Tour", "Activities & tours", "Private boat day, Amalfi Coast", "BOAT-4410", date(2027, 6, 13), None, "Positano", 650, "EUR", "Partly", 150, date(2027, 4, 20), date(2027, 5, 30), "Balance overdue"),
    ("Ferry", "Local transport", "Ferry Positano → Capri (return)", "", date(2027, 6, 14), None, "Positano pier", 76, "EUR", "No", None, date(2027, 5, 30), None, ""),
    ("Spa", "Spa & treats", "Couples massage", "", date(2027, 6, 15), None, "Positano", 240, "EUR", "No", None, date(2027, 5, 29), date(2027, 6, 13), ""),
    ("Hotel", "Accommodation", "Palazzo Mare, Naples (1 night)", "PM-30917", date(2027, 6, 16), date(2027, 6, 17), "Naples", 210, "EUR", "No", None, date(2027, 6, 16), date(2027, 6, 14), "Pay at hotel"),
    ("Insurance", "Insurance & fees", "Travel insurance, 2 people", "INS-90233", date(2027, 6, 7), date(2027, 6, 17), "", 186, "USD", "Yes", None, None, None, ""),
]

ITINERARY = [  # city, morning, afternoon, evening, sleep
    ("Fly out", "Pack, last checks", "Flight to Rome", "Overnight flight", "On the plane"),
    ("Rome", "Land, check in, nap", "Trastevere walk", "Dinner, Trastevere", "Hotel Via Antica"),
    ("Rome", "Vatican early-entry tour", "Gelato + Pantheon", "Rooftop drinks", "Hotel Via Antica"),
    ("Rome", "Colosseum area", "Free afternoon", "Cooking class (to book)", "Hotel Via Antica"),
    ("To Positano", "Train to Naples", "Transfer to Positano", "Sunset at the beach", "Casa Limone"),
    ("Positano", "Beach morning", "Path of the Gods (easy part)", "Dinner with a view", "Casa Limone"),
    ("Amalfi Coast", "Private boat day", "Swim stops", "Lazy evening", "Casa Limone"),
    ("Capri", "Ferry to Capri", "Blue Grotto (weather)", "Back to Positano", "Casa Limone"),
    ("Positano", "Couples massage", "Shopping", "Farewell dinner", "Casa Limone"),
    ("Naples", "Transfer to Naples", "Pizza tour", "Waterfront walk", "Palazzo Mare"),
    ("Fly home", "Breakfast", "Flight home", "Home!", ""),
]

EXPENSES = [  # date, category, description, amount, currency, paid by, method
    (date(2027, 3, 2), "Shopping & souvenirs", "Swimsuits + beach bag", 140, "USD", "Maya", "Card"),
    (date(2027, 3, 18), "Other", "Travel adapters + luggage tags", 32, "USD", "Jordan", "Card"),
    (date(2027, 4, 2), "Insurance & fees", "Passport photos", 30, "USD", "Shared", "Card"),
    (date(2027, 4, 10), "Shopping & souvenirs", "Packing cubes", 45, "USD", "Maya", "Card"),
]

FUND = [  # from, amount, date, via, earmarked for, thank-you sent
    ("Grandma Rose", 300, date(2027, 2, 14), "Honeymoon fund", "Boat day", "Yes"),
    ("Aunt Lisa & Tom", 150, date(2027, 3, 1), "Honeymoon fund", "Couples massage", "Yes"),
    ("The Carters", 100, date(2027, 3, 5), "Honeymoon fund", "Dinner with a view", "Yes"),
    ("Chloe Bennett", 75, date(2027, 3, 9), "Transfer", "Gelato fund", "No"),
    ("Work friends", 250, date(2027, 3, 20), "Check", "Vatican tour", "No"),
    ("Uncle Ray", 200, date(2027, 4, 2), "Honeymoon fund", "Capri ferry + lunch", "No"),
    ("Sophie & Liam", 100, date(2027, 4, 11), "Honeymoon fund", "Cooking class", "No"),
]

PACKING = [  # item, category, for
    ("Passports", "Documents", "Both"), ("Driver's licenses", "Documents", "Both"), ("Travel insurance details", "Documents", "Both"),
    ("Printed bookings / offline copies", "Documents", "Both"), ("Credit cards (no foreign fee)", "Documents", "Both"),
    ("Some local cash", "Documents", "Both"), ("Marriage certificate copy (if names changed)", "Documents", "Both"),
    ("Phone + charger", "Electronics", "Both"), ("Travel adapters", "Electronics", "Both"), ("Power bank", "Electronics", "Both"),
    ("Headphones", "Electronics", "Both"), ("Camera + memory card", "Electronics", "Both"),
    ("Swimsuits", "Clothes", "Both"), ("Sundresses / shorts", "Clothes", "Both"), ("Dinner outfits", "Clothes", "Both"),
    ("Light jacket", "Clothes", "Both"), ("Walking shoes", "Clothes", "Both"), ("Sandals", "Clothes", "Both"),
    ("Sleepwear", "Clothes", "Both"), ("Underwear & socks", "Clothes", "Both"), ("Scarf (for churches)", "Clothes", "Both"),
    ("Sunglasses", "Beach", "Both"), ("Sunscreen", "Beach", "Both"), ("Beach towel / sarong", "Beach", "Both"),
    ("Hat", "Beach", "Both"), ("Snorkel mask", "Beach", "Both"),
    ("Toothbrushes + toothpaste", "Toiletries", "Both"), ("Skincare", "Toiletries", "Both"), ("Makeup", "Toiletries", "Both"),
    ("Razor", "Toiletries", "Both"), ("Medications", "Health", "Both"), ("Pain relief / plasters", "Health", "Both"),
    ("Motion sickness tablets (boat!)", "Health", "Both"), ("Reusable water bottles", "Other", "Both"),
    ("Day backpack", "Other", "Both"), ("Packing cubes", "Other", "Both"),
]

PREP = [  # task, when, owner
    ("Check passports are valid long enough for your destination", "3+ months", "Both"),
    ("Check entry rules (visa / travel authorization) for every country", "3+ months", "Both"),
    ("Book flights in the names that match your passports", "3+ months", "Both"),
    ("Book hotels and check free-cancellation dates", "3+ months", "Both"),
    ("Buy travel insurance", "2 months", "Both"),
    ("Check vaccinations / health advice", "2 months", "Both"),
    ("Book tours and special dinners", "2 months", "Both"),
    ("Tell hotels you're on your honeymoon", "1 month", "Both"),
    ("Set up a phone / data plan for abroad", "1 month", "Both"),
    ("Tell your bank you're travelling", "2 weeks", "Both"),
    ("Arrange pet / house sitter", "2 weeks", "Both"),
    ("Download offline maps + booking apps", "1 week", "Both"),
    ("Save copies of passports and bookings offline", "1 week", "Both"),
    ("Online check-in", "2 days", "Both"),
    ("Pack (use the Packing List tab)", "2 days", "Both"),
    ("Set out-of-office replies", "2 days", "Both"),
    ("Pay final hotel balances due before arrival", "1 week", "Both"),
    ("Leave a copy of the itinerary with family", "Day of", "Both"),
]
