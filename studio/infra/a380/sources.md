# A380-01 — fact check and sources

Status: v1 (2026-12-01). **Verification limit:** WebFetch could not open airbus.com, easa.europa.eu, aviationa2z.com, executivetraveller.com (host outside the session's allowed network). Every fact below was seen only as a web-search result summary/snippet that cites the URL, not by reading the full page. So "primary source" here means "the search tool reported the primary page said this". Pages must be opened and compared before upload (wording check). No paid tool used.

Tags: [Certain] seen in a primary-source snippet and consistent; [Likely] snippet-only or secondary source; [Guessing] not verified, NOT in script.

## Facts used in the script
| # | Fact (as narrated) | Source / URL | Tag |
|---|---|---|---|
| 1 | A380 has three decks | Airbus story "The unique A380 experience: cabin crew perspectives" airbus.com/en/newsroom/stories/2019-04-the-unique-a380-experience-cabin-crew-perspectives | [Certain] |
| 2 | On the lowest deck there is a resting area for cabin crew with bunk beds and a private restroom | same Airbus story (snippet quote) | [Likely] snippet-only; airline-specific |
| 3 | Airlines could choose crew-rest location; most common = 12-berth module under the main deck, space otherwise cargo | simpleflying.com/spacious-sleeping-quarters-airbus-a380-crew-members-escape-long-haul-flights/ ; executivetraveller.com/pilot-cabin-crew-rest-areas-a350-a380-777-787 | [Likely] secondary |
| 4 | Qantas: block of 12 bunks below the main deck | same two pages (search summary) | [Likely] |
| 5 | Other airlines place rest areas on other decks; sources disagree (Emirates) | simpleflying.com/crew-rest-sleep-long-haul-emirates-airbus-a380-flights/ vs other Simple Flying page | [Certain that sources disagree]; Emirates location NOT stated in script |
| 6 | Pilots: separate rest area, often near the cockpit | Simple Flying / Executive Traveller summaries; behind-the-cockpit location varies by airline | [Likely]; script says "often" |
| 7 | Certified max 853 passengers | airbus.com/en/products-services/commercial-aircraft/passenger-aircraft/a380 | [Certain] |
| 8 | Typical four-class layout 545 seats | Airbus A380 Facts and Figures (airbus.com/sites/g/files/jlcbta136/files/2022-02/Airbus-A380-Facts-and-Figures-February-2022.pdf) | [Likely] snippet |
| 9 | Range about 8,000 nm (14,800 km) with passengers | Airbus A380 product page | [Certain] |
| 10 | Max fuel 320,000 liters (~84,500 US gal, computed 320000/3.785) | Airbus Facts and Figures | [Likely] |
| 11 | Dubai–Auckland: longest A380 nonstop, 14,193 km | aviationweek.com/air-transport/airports-networks/top-ten-farthest-a380-flights-world | [Likely] snippet |
| 12 | Auckland–Dubai scheduled about 17 h 15 min | fortune.com/2016/03/02/emirates-longest-flight/ (and others in results) | [Likely]; 2016 schedule, may have changed |
| 13 | Qantas Sydney–Dallas about 16 h 50 min–16 h 55 min | traveller.com.au / businesstraveller.com ten-world's-longest-flights (search summary) | [Likely]; script says "close to seventeen hours" |
| 14 | EASA special condition D-04 (A380 crew rest): in flight occupancy capped at installed bunks/seats; restricted at taxi, takeoff, landing | easa.europa.eu/sites/default/files/dfu/certification-docs-special-condition-Special-Condition-D-04.pdf | [Likely] snippet; PDF not opened |
| 15 | Augmented crew = more than minimum so each member can leave post and be replaced by another qualified member | EASA ORO.FTL / CS FTL.1.205 (regulatorylibrary.caa.co.uk/965-2012/...CS FTL 1 205 Flight duty period.htm) | [Likely] |
| 16 | Class 1 rest facility = bunk or surface allowing flat/near-flat sleeping position | same EASA text | [Likely] |
| 17 | Max FDP with class 1 rest: 3 pilots (1 extra) 16 h; 4 pilots (2 extra) 17 h; class 3: 14 h / 15 h | same CS FTL.1.205 fragment; snippet also gave class 2: 15 h / 16 h | [Likely] fragment, **verify against current ORO.FTL.205 table**; loose class 2/3 sentence replaced in script by "With a lesser rest facility, the limits are lower." (2026-12-01) |
| 18 | FDP = whole duty period, not time in the air | EASA FTL definitions | [Likely] general |
| 19 | EASA FAQ: extended augmented limits apply regardless of circadian low when crew augmented and facilities meet standard | EASA FAQ index 17-2 (search summary) | [Likely] |
| 20 | Other countries have their own rules | general | [Certain] |

## Statements deliberately NOT in the script ([Guessing], unverified)
- How many cabin crew work an A380 long-haul; hours each crew member sleeps; rotation order and length; meals served per flight; report times; what crew do in the last hour in detail; Emirates rest-area location; bunk size, curtain, belt details; US FAA limits.
- The script says so on screen ("what we don't know") rather than inventing a schedule.

## Before the voice is generated (blocking)
1. Open items 2, 14, 15-19 on the primary pages and compare wording. Needs airbus.com and easa.europa.eu in the session's allowed network, or the owner checks them.
2. Item 17: fix the sentence about "lesser seats" to the exact class 2/class 3 figures.
3. General framing sentences in the script (galleys loaded before departure, crew briefed before boarding, safety duties continue in the cruise) are common-knowledge [Likely], no single source; keep or cut on the owner's call.

## Check attempt 2026-12-01 (second pass)
airbus.com and easa.europa.eu now resolve by curl, but both return bot-protection pages (Incapsula / client challenge), not content; WebFetch still cannot resolve them. No content was read, no workaround attempted. Items 2 and 14-19 stay [Likely]. Voice NOT generated, LEDGER not written (no spend).
