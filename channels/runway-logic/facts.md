# Runway Logic: fact sheet

Labels: **confirmed** (official / primary source), **reported** (press or company claim), **estimate** (our math).
Official pages (transportation.gov, bts.gov, ecfr.gov, atpco.net) are not reachable from the build container; the figures below
come from those pages as quoted in search results. Re-check each on the official page before upload (TODO).

## Video 01: airline ticket prices
| Fact | Label | Source |
|---|---|---|
| American Airlines' own team estimated its yield management system brought a quantifiable benefit of $1.4B over the prior three years, with >$500M a year expected to continue | confirmed (company estimate, peer-reviewed paper) | Smith, Leimkuhler & Darrow, "Yield Management at American Airlines", *Interfaces* 22(1), Feb 1992, https://pubsonline.informs.org/doi/10.1287/inte.22.1.8 |
| The system split the problem into overbooking, discount allocation and traffic management | confirmed | same paper (abstract) |
| US domestic scheduled flights, monthly load factor Jan–Oct 2024: 83.0% (Mar) to 84.5% (Jun) | confirmed | BTS T-100 via FRED series LOADFACTORD, https://fred.stlouisfed.org/data/LOADFACTORD |
| ATPCO: more than 357 million fares; 17.6 million fare/rule changes daily | reported (company figure) | https://atpco.net/about |
| US domestic fares filed with ATPCO four times on weekdays (10am, 1pm, 4pm, 8pm ET), once on weekends | reported | https://thepointsguy.com/news/timing-of-airline-fare-sales/ |
| Q4 2024: 10 US reporting marketing carriers, involuntary denied boarding rate 0.25 per 10,000 passengers (Q4 2023: 0.20) | confirmed | DOT Air Travel Consumer Report, Dec 2024 / full-year 2024, https://www.bts.gov/newsroom/air-travel-consumer-report-december-2024-full-year-2024-numbers |
| 0.25 per 10,000 ≈ 1 in 40,000 passengers | estimate | our math |
| Involuntarily bumped, domestic, arriving 1–2 h late: 200% of one-way fare, airline may cap at $1,075; over 2 h (over 4 h international): 400%, may cap at $2,150 | confirmed | DOT "Bumping & Oversales", https://www.transportation.gov/individuals/aviation-consumer-protection/bumping-oversales ; 14 CFR 250.5 |
| Airlines must ask for volunteers before bumping anyone involuntarily | confirmed | 14 CFR 250.2b, https://www.ecfr.gov/current/title-14/chapter-II/subchapter-A/part-250 |
| Expedia 2025 Air Hacks (ARC data, Jan–Oct 2024 economy round trips): Sunday cheapest day to book, ~6% domestic / ~17% international vs Monday or Friday | reported | https://www.expedia.com/newsroom/expedia-2025-air-hacks-report-flight-prices-down-august-is-the-cheapest-month-and-sunday-is-the-best-day-to-book |
| Same report: book domestic 1–3 months ahead, ~25% cheaper than last-minute | reported | same |
| "$89 vs $412 in the same row" | **illustrative example, not a real fare**; always labelled EXAMPLE on screen | — |
| Fare classes ("buckets") use single-letter booking codes (e.g. Y, B, M); airlines close cheaper buckets as they sell | confirmed (industry practice) | ATPCO / IATA booking class conventions; general description, no figures |
