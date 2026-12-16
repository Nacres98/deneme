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

## Video 02: air traffic control
Official pages (faa.gov) are not reachable from the build container; figures come from search-result copies. Re-check before upload (TODO).
| Fact | Label | Source |
|---|---|---|
| FAA handles ~44,360 flights a day on average (~16.19M a year); 14,000+ air traffic controllers | confirmed (FAA) | FAA "Air Traffic By the Numbers", https://www.faa.gov/airtraffic/air-traffic-numbers |
| ~5,500 aircraft in the sky at peak operational times (US) | confirmed (FAA) | same page |
| 527 FAA airport traffic control towers | confirmed (FAA) | same page |
| 21 Air Route Traffic Control Centers ("Centers") handle the en-route phase; each is split into sectors | confirmed (FAA) | FAA ATC facilities, https://www.faa.gov/about/office_org/headquarters_offices/ato/service_units/air_traffic_services/artcc ; FAA JO 7110.65 |
| A flight passes tower → TRACON (approach/departure) → Center(s) → TRACON → tower; each change is a "handoff" | confirmed (FAA procedure) | FAA JO 7110.65 §5-4 (handoffs) |
| Radar separation: 3 miles near a terminal radar (<40 mi from antenna), 5 miles en route (below FL600) | confirmed (FAA) | FAA JO 7110.65 §5-5, https://www.faa.gov/air_traffic/publications/atpubs/atc_html/chap5_section_5.html |
| Vertical separation: 1,000 ft at most cruise levels (2,000 ft at the highest levels) | confirmed (FAA/ICAO, simplified) | FAA JO 7110.65 §4-5; we say "usually 1,000 feet" |
| 30 Jun 1956: TWA Super Constellation and United DC-7 collided over the Grand Canyon, 128 killed; flying "off airways" in uncontrolled airspace | confirmed | FAA Lessons Learned, https://www.faa.gov/lessons_learned/transport_airplane/accidents/N6902C |
| The crash was a major factor in creating the Federal Aviation Agency (Federal Aviation Act, 1958); renamed Administration in 1967 | confirmed (FAA) | same FAA page; FAA Historical Chronology |
| Standard holding pattern: racetrack, 1-minute inbound leg at or below 14,000 ft (1.5 min above); planes stacked at different altitudes | confirmed (FAA AIM 5-3-8 / AIP ENR 1.9) | https://www.faa.gov/air_traffic/flight_info/aeronav/acf/media/RDs/21-01-350_Holding_Pattern_Leg_Lengths.pdf |
| Over the North Atlantic there is little radar; routes are organised in daily "tracks" (published by Shanwick/Gander) | confirmed (NATS/NAV CANADA, via search) | https://navcanada.ca/en/news/blog/why-your-next-flight-over-the-north-atlantic-might-be-safer-faster-and-use-less-fuel.aspx |
| Since 27 Mar 2019 satellite ADS-B (Aireon on Iridium NEXT) gives position updates about every 8 seconds; before, reports came roughly every 14 minutes | reported | same; airguide/aviation today coverage |
| TCAS II gives "resolution advisories": one plane told to climb, the other to descend; US law required TCAS on airliners (30+ seats) by end of 1993 | reported (FAA AC 120-55C for RA; dates from Flight Safety Foundation) | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC%20120-55C.pdf ; https://flightsafety.org/asw-article/80-years-of-aviation-safety-3/ |
| Controllers talk to many aircraft on one frequency; pilots read back clearances | confirmed (FAA AIM ch. 4) | FAA AIM 4-4-7 |
| 2025: more than 17 million FAA flights (17.2M reported), busiest year in 15+ years | confirmed (FAA bulletin 8 Jan 2026) / 17.2M reported | https://content.govdelivery.com/accounts/USAFAA/bulletins/4033f50 |
| Busiest day of 2025: Thursday 17 July, 56,676 flights (24 July: 55,944) | confirmed (FAA bulletin) | same |
| → 56,676 is ~28% above the 44,360 daily average | estimate | our math (56,676 / 44,360) |
| TSA record: 3.13M passengers screened on Sun 30 Nov 2025 (previous record 3.09M, 22 Jun 2025) | reported (TSA via AP/KSL) | https://www.ksl.com/article/51412679/us-screened-record-313-million-airline-passengers-on-sunday |
| ~11,000 Certified Professional Controllers (April 2026) at 300+ facilities, ~4,000 more in training; full staffing target 12,563 | confirmed (FAA release, May 2026) | FAA workforce plan 2026–2028, https://www.faa.gov/sites/faa.gov/files/Air-Traffic-Controller-Workforce-Plan-2026-2028.pdf |
| FAA hired 2,028 controller trainees in FY2025, most since 2008 | confirmed (FAA) / CBS reported 2,026 | https://www.faa.gov/newsroom/faa-releases-bold-new-air-traffic-controller-hiring-plan ; CBS News |
| Becoming fully certified takes years (CBS: "roughly four years"; varies by facility) | reported | https://www.cbsnews.com/news/air-traffic-controller-shortage-government-shutdown |
| Controllers must retire at 56 (Public Law 92-297, 1972) | confirmed (FAA CAMI report) | https://www.faa.gov/data_research/research/med_humanfacs/oamtechreports/2000s/2005/0506 |
| Hiring alone is projected not to close the gap because of expected departures | reported (Flying, on the FAA plan) | https://www.flyingmag.com/faa-unveils-atc-staffing-blueprint |
| TCAS II resolution advisories are coordinated between two equipped aircraft so they don't manoeuvre in the same direction | confirmed (FAA) | FAA AC 120-55C, https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC%20120-55C.pdf |

## Shorts 07–08: Christmas travel (added 2026-12-06)
| Claim | Label | Source |
|---|---|---|
| TSA expected to screen about 44.3 million travelers Dec 19, 2025 – Jan 4, 2026; busiest projected day Sunday Dec 28, about 2.86 million | confirmed (TSA forecast; page read via news, tsa.gov unreachable from the build container) | https://www.tsa.gov/news/press/releases/2025/12/22/tsa-prepares-for-holiday-travel-season-cap-record-year ; https://thehill.com/policy/transportation/5661194-tsa-predicts-record-breaking-holiday-travel/ |
| A4A named Dec 19, 20, 21, 26 and 28 (2025) as the busiest days of the winter holiday period; 52.6M passengers expected | confirmed (Airlines for America) | https://airlines.org/news-update/u-s-airlines-expecting-record-number-of-passengers-over-the-winter-holidays/ |
| NerdWallet analysis of TSA checkpoint numbers 2021–2025: Dec 25 the least crowded day of the holiday stretch, Dec 24 second; New Year's Eve/Day the quietest return days | reported (NerdWallet) | https://www.nerdwallet.com/travel/learn/flying-for-christmas-best-days ; https://www.travelpulse.com/news/airlines-airports/heres-your-last-minute-christmas-travel-cheat-sheet |
| Christmas 2026 falls on a Friday; Sunday after = Dec 27, 2026 | calendar | — |
| "Sunday Dec 27, 2026 likely busiest" | our estimate (pattern of past years; official 2026 forecast not yet published on Dec 6) | — |

## Video 03: airfares and jet fuel (added 2026-12-06; official pages unreachable from the build container, read via search; recheck before upload)
| Claim | Label | Source |
|---|---|---|
| CPI airline fares +22.4%, Sep 2025 → Sep 2026 | confirmed (BLS) | https://www.bls.gov/news.release/pdf/cpi.pdf |
| Jet fuel ~$99/bbl in February 2026, $209 in April (IATA jet fuel monitor) | reported (NPR / Fortune citing IATA) | https://www.kjzz.org/npr-top-stories/2026-10-23/jet-fuel-prices-hit-a-record-and-holiday-airfares-soar-higher |
| Fuel nearly one third of airline operating costs in 2026, vs about a quarter in 2025 | reported (IATA) | same |
| US airlines' cost per gallon: $2.30 (Sep 2025) → $3.86 (Sep 2026), +67.7% | confirmed (BTS) | https://www.bts.gov/newsroom/us-airlines-september-2026-aviation-fuel-cost-down-43-consumption-down-78-and-fuel-cost |
| A 737-800 burns roughly 850 US gal/hour at cruise (MAX 8 ~720–750) | reported (approximate, aviation references) | https://flyawaysimulation.com/ask/answers/boeing-737-fuel-consumption-per-hour/ |
| ~4,000 gal coast to coast; +$1.56/gal ≈ +$6,240 per trip ≈ +$39 per seat (160 seats) | our math, illustrative | — |
| Capacity: United ~5% trim, Delta ~3.5 points, Southwest halved planned growth | reported | https://abc17news.com/money/cnn-business-consumer/2026/09/17/airlines-are-cutting-cheaper-flights-amid-latest-jet-fuel-spike/ ; https://www.travelerstoday.com/articles/61016/20260920/fewer-flights-higher-fares-three-us-airlines-warn-q4-capacity-cuts-amid-fuel-spike.htm |
| Airlines cutting cheaper/off-peak flights first | reported (CNN) | https://abc17news.com/money/cnn-business-consumer/2026/09/17/airlines-are-cutting-cheaper-flights-amid-latest-jet-fuel-spike/ |
| Argus US Jet Fuel Index: $4.88/gal early April peak → $2.70 in June; fares stayed elevated | reported (NPR) | https://www.kjzz.org/npr-top-stories/2026-10-23/jet-fuel-prices-hit-a-record-and-holiday-airfares-soar-higher |
| Delta CEO: "Airfares are a function of supply and demand" | reported | https://www.scrippsnews.com/us-news/airlines-looking-for-fare-increases-to-stick-even-when-jet-fuel-costs-fall |
| Few spare aircraft; four large US carriers | reported (Boston Globe) | https://www.bostonglobe.com/2026/09/28/nation/high-airfares-could-stick-around-even-if-jet-fuel-prices-fall/ |
| September 2026 all-time monthly high for jet fuel ($4.37/gal spot, A4A) | reported (Skift) | https://skift.com/2026/10/08/higher-airfares-are-here-to-stay-but-dont-expect-airline-profits-to-increase/ |
| Delta expects ~$6B higher fuel costs in 2026; several carriers cut 2026 profit forecasts despite record revenue | reported (Reuters via aggregators) | https://www.travelerstoday.com/articles/61016/20260920/fewer-flights-higher-fares-three-us-airlines-warn-q4-capacity-cuts-amid-fuel-spike.htm |

## Video 04: airport food prices (added 2026-12-07; airport/agency pages unreachable from the build container, read via search results; RECHECK each before upload)
| Claim | Label | Source |
|---|---|---|
| "Same item $X before security, $Y after" in the hook | **illustrative example, labelled EXAMPLE on screen** | — |
| Deliveries to the secure side must be screened, often scheduled off-peak; limited storage behind security means smaller, more frequent deliveries | reported (industry explainers) | https://viewfromthewing.com/why-airport-food-costs-so-much-high-rents-costly-operations-and-price-rules-shops-get-to-work-around/ ; https://www.tastingtable.com/2215412/why-affordable-airport-food-disappeared-prices-soar/ |
| Airport workers with secure-area access need a badge after a fingerprint-based criminal history check | confirmed (TSA rule) | 49 CFR 1542.209, https://www.ecfr.gov/current/title-49/subtitle-B/chapter-XII/subchapter-C/part-1542/subpart-C/section-1542.209 |
| Port Authority airport minimum wage (JFK, LaGuardia, Newark): $21.25/hour from Jan 1, 2026 | confirmed (PANYNJ) | https://www.panynj.gov/content/dam/airports/index/amended-airport-minimum-wage-2025.pdf |
| Food & beverage concessionaires typically pay the airport a percentage of gross sales (commonly ~10–18%) or a minimum annual guarantee, whichever is greater | reported (ACRP Report 54; industry summaries of ACI-NA benchmarking) | https://crp.trb.org/acrp0715/wp-content/themes/acrp-child/documents/045/original/ACRP_54_Resource_Manual_for_Airport_In-Terminal_Concessions.pdf |
| US airports, FY2023 non-aeronautical revenue ≈ $13.2B; parking & ground transportation ≈ $6.0B (~46%); rental cars ≈ $2.4B; food & beverage ≈ $0.98B (~7%) | reported (ACI-NA summary of FAA CATS data) | https://airportscouncil.org/wp-content/uploads/2025/07/20250619-ACI-NA-Concession-Survey_BM-Success.pdf ; FAA CATS https://cats.airports.faa.gov/ |
| ACI-NA 2025 concessions survey (2024 data): 77% of responding airports (80% of large hubs) use "street pricing plus a percentage" | reported (ACI-NA, via search) | same ACI-NA PDF |
| Street + 15%: Detroit DTW (approved March 2025), Atlanta ATL; MSP moved from +10% to +15% | reported (airport documents via search) | https://cdn.metroairport.com/uploads/business_documents/PDFs/Concessions/Pricing%20Policy%20Update%20Guide%20August%202025.pdf |
| San Francisco SFO: street + 10% (plus a 2% employee health fee) | reported | https://pilotsview.substack.com/p/why-airport-food-costs-14-for-a-bagel |
| Portland PDX: street pricing with no markup; Pittsburgh PIT: street pricing since the Airmall opened in 1992 | reported | same; https://thepointsguy.com/news/pricey-airport-food/ |
| PANYNJ: 2020 board street pricing policy; manual says up to street + 15% (press in 2022 quoted 10%) → script says only "a pricing rule" for NY | reported (conflicting %) | https://www.panynj.gov/content/dam/airports/pdfs/PANYNJ_StreetPricingManual_V4.0_2025.pdf |
| LaGuardia Terminal C, summer 2021: a beer sold for $27; Port Authority Inspector General found 25 customers charged $23 or $27, violating street pricing; refunds; May 2022 crackdown and travelers asked to report violations | reported (CBS News, Fortune) | https://www.cbsnews.com/news/beer-airport-27-laguardia-otg ; https://fortune.com/2022/05/17/27-dollar-beer-laguardia-airport-port-authority/ |
| Empty water bottles are allowed through the checkpoint; solid food is allowed; liquids follow 3-1-1 | confirmed (TSA "What can I bring?") | https://www.tsa.gov/travel/security-screening/whatcanibring/items/empty-water-bottle ; https://www.tsa.gov/travel/security-screening/whatcanibring/food |

## Video 05: checked bags (added 2026-12-07; DOT/SITA/IATA pages read via search results; RECHECK before upload)
| Claim | Label | Source |
|---|---|---|
| US airlines, September 2026: 139,962 mishandled bags out of 35,633,712 enplaned = 0.39 per 100 bags; Allegiant lowest (0.24) | reported (DOT Air Travel Consumer Report, Nov 2026, via trade press) | https://www.transportation.gov/airconsumer/air-travel-consumer-reports ; https://www.travelmarketreport.com/ |
| First half of 2026: 0.49 mishandled per 100 bags (H1 2025: 0.52); American highest among large carriers (0.73) | reported (DOT ATCR via trade press) | same |
| 2024 worldwide: 6.3 mishandled bags per 1,000 passengers, ~33.4M bags; 74% delayed, 18% damaged, 8% lost or stolen | reported (SITA Baggage IT Insights 2025) | https://www.sita.aero/resources/surveys-reports/baggage-it-insights-2025/ |
| 2025 worldwide: 4.9 per 1,000 passengers (−23%), ~24M bags; transfers involved in 39% of mishandled bags; cost to industry ~$6.3B (~$260 per bag) | reported (SITA Baggage IT Insights 2026, via SITA press release / CAPA) | https://www.sita.aero/pressroom/news-releases/ |
| DOT final rule (Federal Register 2024-07177, published Apr 26, 2024): checked-bag fee refund if a bag is significantly delayed: not delivered within 12 h of a domestic flight's arrival, 15 h (international, flight ≤12 h) or 30 h (international, flight >12 h); airline compliance from Oct 28, 2024 | confirmed (US DOT / Federal Register) | https://www.federalregister.gov/documents/2024/04/26/2024-07177/refunds-and-other-consumer-protections ; https://www.transportation.gov/briefing-room/biden-harris-administration-announces-final-rule-requiring-automatic-refunds-airline |
| IATA Resolution 753 (in effect June 1, 2018): member airlines track bags at at least four points (check-in, loading, transfer, arrival) | confirmed (IATA) | https://www.iata.org/en/programs/ops-infra/baggage/baggage-tracking/ |
| TSA screens about 1.3 million checked bags a day for explosives; most need no physical search; if a bag is opened a "notice of baggage inspection" is left inside | confirmed (TSA) | https://www.tsa.gov/travel/security-screening |
| Belt maze / scanner / sorter / cart / hold sequence and "45 minutes" | illustrative (typical flow; exact layouts and minimum check-in times vary by airport/airline) | — |
| "1 in 250 bags" ≈ 0.39 per 100 | our math | — |

## Landing in fog (video 06)
| Fact | Label | Source |
|---|---|---|
| ILS = two radio beams: the localizer gives left/right guidance along the runway centerline; the glide slope gives the descent path, normally set to 3° above horizontal | confirmed (FAA AIM ch. 1 §1) | https://www.faa.gov/air_traffic/publications/atpubs/aim_html/chap1_section_1.html (mirror: https://faraim.org/faa/aim/52/aim-52.html) |
| Approach categories by decision height (DH): CAT I ≥ 200 ft (RVR ≥ 550 m); CAT II 100–200 ft (RVR ≥ 300 m); CAT IIIA < 100 ft or no DH (RVR ≥ 175 m); CAT IIIB < 50 ft or no DH (RVR ≥ 50 m); CAT IIIC no DH, no RVR limit | confirmed (ICAO categories as published in national AIPs; figures vary slightly by country) | Airservices Australia AIP SUP https://www.airservicesaustralia.com/aip/current/sup/a14-h15.pdf ; CASA https://www.casa.gov.au/aeroplane-low-visibility-operations-conduct-and-approvals |
| At DH the pilot may continue only with the required runway visual references in sight; otherwise a missed approach (go-around) | confirmed (US rule) | 14 CFR 91.175, https://www.ecfr.gov/current/title-14/section-91.175 |
| CAT III needs operator authorization (FAA OpSpec C060), an approved training program and qualified pilots | confirmed (FAA) | FAA Notice 8900.182 https://www.faa.gov/documentLibrary/media/Notice/N%208900.182.pdf ; FAA Order 8400.13F https://www.faa.gov/documentLibrary/media/Order/FAA_Order_8400.13F.pdf |
| Autoland: two, often three, independent autopilots work together; the crew supervises | reported | https://en.wikipedia.org/wiki/Autoland |
| First airliner certified for CAT III: Sud Aviation Caravelle, 28 Dec 1968 | reported | https://en.wikipedia.org/wiki/Autoland ; https://www.airlineratings.com/articles/foggy-landings |
| Heathrow: ~44 arrivals/hour in good weather vs 22–30 under low visibility procedures (1996–2001 data), mostly to protect the ILS beams from interference | reported (ICAO conference paper) | https://www.icao.int/sites/default/files/Meetings/AMC/MA/Eleventh%20Air%20Navigation%20Conference%20%28ANConf11%29/anconf11_ip040_app_en.pdf |
| Low visibility procedures limit vehicles/aircraft near the runway and set a lower movement rate | confirmed (UK MAA RA3274) | https://assets.publishing.service.gov.uk/media/6062d262e90e072d99697546/RA3274_Issue_5.pdf |
| → up to ~half the landings per hour (22 vs 44) | estimate | our math |
| A 3° glide path descends ~318 ft per nautical mile (tan 3° × 6,076 ft) | estimate | our math |
| 50 m ≈ 165 ft (CAT IIIB minimum RVR) | estimate | unit conversion |

## The tiny hole in the window (Short 09, "Plane Secrets")
No official Boeing/Airbus page was reachable from here, so every line is *reported* (consistent across independent outlets).
| Fact | Label | Source |
|---|---|---|
| A cabin window is a stack of panes: an outer pane, a middle pane and an inner (scratch) pane on the cabin side | reported | https://fortune.com/2015/06/01/airplane-window-holes/ ; https://time.com/4725944/tiny-hole-airplane-windows-travel |
| The tiny "breather" / "bleed" hole is in the middle pane, near the bottom | reported | https://fortune.com/2015/06/01/airplane-window-holes/ ; https://www.globalair.com/articles/why-do-airplane-windows-have-tiny-holes/11063 |
| It equalizes pressure between the cabin and the gap between the panes, so the outer pane carries the cabin pressure load | reported | https://time.com/4725944/tiny-hole-airplane-windows-travel ; https://gizmodo.com/why-is-there-a-hole-in-airplane-windows-1703660371 |
| The middle pane is a fail-safe: it holds the pressure if the outer pane fails | reported | https://fortune.com/2015/06/01/airplane-window-holes/ ; https://gizmodo.com/why-is-there-a-hole-in-airplane-windows-1703660371 |
| The hole lets moisture out of the gap, so the window does not fog or frost up | reported | https://time.com/4725944/tiny-hole-airplane-windows-travel ; https://www.globalair.com/articles/why-do-airplane-windows-have-tiny-holes/11063 |

## East is faster: the jet stream (Short 10, "Plane Secrets")
| Fact | Label | Source |
|---|---|---|
| The jet stream is a band of fast wind high in the atmosphere that blows mainly from west to east | confirmed (NOAA) | https://scijinks.gov/jet-stream/ ; https://www.noaa.gov/node/10335 |
| Jet stream winds average about 110 mph and can exceed 200 mph | reported (NOAA figure as cited by Fox Weather) | https://foxweather.com/learn/what-is-the-jet-stream |
| Eastbound flights use it as a tailwind; westbound flights plan around the headwind, so the same route is usually faster eastbound (e.g. New York → London vs London → New York) | reported | https://theconversation.com/why-does-it-take-longer-to-fly-from-east-to-west-on-an-airplane-151180 ; https://www.slashgear.com/1925985/why-atlantic-crossings-are-faster-from-north-america-to-europe ; https://thepointsguy.com/guide/planes-fly-faster-east-than-west-jet-stream/ |

## Curved flight routes (Short 11, "Plane Secrets")
| Fact | Label | Source |
|---|---|---|
| The shortest path between two points on a sphere is a great circle | confirmed (geometry; Smithsonian explainer) | https://timeandnavigation.si.edu/node/525 ; https://www.flightradar24.com/blog/aviation-explainer-series/flight-paths-and-great-circles-why-are-great-circles-the-shortest-flight-path/ |
| Flat (Mercator-style) maps stretch areas near the poles, so great-circle routes look curved on them | confirmed (cartography) | https://gisgeography.com/great-circle-geodesic-line-shortest-flight-path/ |
| Real routes also deviate from the great circle for winds, airspace and rules | reported | https://www.flightradar24.com/blog/aviation-explainer-series/flight-paths-and-great-circles-why-are-great-circles-the-shortest-flight-path/ |

## Airplane toilets (Short 12)
| Fact | Label | Source |
|---|---|---|
| Airliner vacuum toilets: flushing opens a valve to the waste tank, which is at lower pressure than the cabin, so air pulls the waste through; a small rinse of water is used (on the ground a vacuum blower provides the suction) | reported | https://aerocorner.com/blog/how-airplane-toilets-work/ ; https://www.popsci.com/science/how-do-airplane-toilets-work/ ; https://www.fzt.haw-hamburg.de/pers/Scholz/materialFS/FS-Notes-ATA38.pdf |
| Waste stays in a sealed tank under the floor (e.g. A321: 170 l); after landing a lavatory service truck connects to the waste port and drains it | reported | https://www.fzt.haw-hamburg.de/pers/Scholz/materialFS/FS-Notes-ATA38.pdf ; https://www.flightradar24.com/blog/aviation-explainer-series/airplane-toilets/ ; https://blog.klm.com/this-is-what-happens-to-your-number-two/ |
| Until about the mid-1980s airliner toilets recirculated a blue deodorising liquid with electric pumps; vacuum toilets were first installed by Boeing in 1982 (James Kemper patent US 3,922,730, 1975) | reported | https://gizmodo.com/what-happens-when-you-flush-a-toilet-on-an-airplane-5953877 ; https://patentimages.storage.googleapis.com/d8/19/cc/5d2c609687370f/US3922730.pdf |
| Vacuum toilets use only a small rinse of water per flush (a fraction of a gallon); water is heavy (about 8.3 lb per US gallon) | reported / physics | https://thepointsguy.com/news/how-airplane-toilets-work/ |

## Airplane mode (Short 13, "Can we…?" format)
| Fact | Label | Source |
|---|---|---|
| FCC rule 47 CFR 22.925: cellular phones carried aboard aircraft must not be operated while the aircraft is airborne; adopted 1991 to protect ground cellular networks from interference | confirmed (federal regulation) | https://www.ecfr.gov/current/title-47/chapter-I/subchapter-B/part-22/subpart-H/section-22.925 ; https://www.law.cornell.edu/cfr/text/47/22.925 |
| FAA: PED use (14 CFR 91.21) is restricted so devices don't interfere with the aircraft's communication and navigation equipment | confirmed (DOT testimony) | https://www.transportation.gov/testimony/cell-phones-aircraft-nuisance-or-necessity |
| Pilots report a buzzing/static sound in their headsets from phones searching for a signal, mostly near the runway | reported (pilot accounts) | https://www.cbsnews.com/minnesota/news/what-happens-dont-put-phone-airplane-mode ; https://www.foxnews.com/travel/pilot-goes-viral-revealing-real-reason-why-you-need-set-your-phone-airplane-mode-before-flying |
| Experts: one phone will not bring a plane down; no known case of a phone disrupting navigation | reported | https://www.cbsnews.com/minnesota/news/what-happens-dont-put-phone-airplane-mode ; https://www.popsci.com/science/is-airplane-mode-necessary/ |

## Lightning (Short 14, "Can we…?" format)
| Fact | Label | Source |
|---|---|---|
| Commercial passenger planes are struck by lightning about once or twice a year on average | reported (NWS / FAA estimate, read via search) | https://www.weather.gov/safety/lightning-planes ; https://avweb.com/flight-safety/risk-management/dont-fear-the-light-respect-it/ |
| The strike usually attaches at a tip (nose, wing tip), the current travels along the conductive outer skin and leaves from another tip (tail); the cabin is shielded | reported | https://www.weather.gov/safety/lightning-planes ; https://livescience.com/32638-do-planes-get-struck-by-lightning.html ; https://time.com/4910412/plane-struck-lightning-safety |
| Airliners are certified to withstand lightning (FAA lightning protection rule, 14 CFR 25.581) | confirmed (federal regulation) | https://www.ecfr.gov/current/title-14/section-25.581 |

## Plane door mid-flight (Short 15)
| Fact | Label | Source |
|---|---|---|
| At cruise the cabin is pressurized to roughly 8 psi above the outside air | reported | https://businessinsider.nl/why-plane-doors-cant-open-mid-flight-2020-2/ ; https://fortune.com/2017/07/25/can-airplane-doors-open-mid-flight/ |
| Most airliner doors are "plug" doors, bigger than their frame, so cabin pressure pushes them shut; you'd have to pull them inward first | reported | https://www.travelpulse.com/news/airlines-airports/why-an-airplane-door-won-t-open-in-mid-flight ; https://www.livescience.com/59750-can-you-open-plane-door-midflight.html |
| Force on a ~6 ft × 3 ft door at 8 psi: 72 in × 36 in = 2,592 in² × 8 ≈ 20,700 lb (pilots quote "20,000+ lb") | our math / reported | our math ; https://smartertravel.com/?p=447938 |

## Bird strikes and engines (Short 16)
| Fact | Label | Source |
|---|---|---|
| FAA rule 14 CFR 33.76: to be certified, turbine engines must pass bird ingestion tests at takeoff power (large single bird: no fire, no uncontained failure, safe shutdown allowed; medium flocking birds: must keep producing thrust) | confirmed (federal regulation) | https://www.ecfr.gov/current/title-14/chapter-I/subchapter-C/part-33/subpart-E/section-33.76 |
| The FAA guidance (AC 33.76-1B) covers how the birds are launched into the running engine; artificial birds may be used | confirmed (FAA advisory circular) | https://www.faa.gov/documentLibrary/media/Advisory_Circular/AC_33.76-1B.pdf |
| 2023 rule added another flocking-bird test at climb conditions | confirmed (Federal Register) | https://public-inspection.federalregister.gov/2023-06413.pdf |
