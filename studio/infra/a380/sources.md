# A380-01 — fact check and sources

Status: v1 (2026-12-01). **Verification limit:** WebFetch could not open airbus.com, easa.europa.eu, aviationa2z.com, executivetraveller.com (host outside the session's allowed network). Every fact below was seen only as a web-search result summary/snippet that cites the URL, not by reading the full page. So "primary source" here means "the search tool reported the primary page said this". Pages must be opened and compared before upload (wording check). No paid tool used.

Tags: [Certain] seen in a primary-source snippet and consistent; [Likely] snippet-only or secondary source; [Guessing] not verified, NOT in script.

## Facts used in the script
| # | Fact (as narrated) | Source / URL | Tag |
|---|---|---|---|
| 1 | A380 has three decks | Airbus story "The unique A380 experience: cabin crew perspectives" airbus.com/en/newsroom/stories/2019-04-the-unique-a380-experience-cabin-crew-perspectives | [Certain] |
| 2 | Airbus story: lowest-deck bunks + private restroom | Airbus story URL returned 404 for the owner | [Guessing] UNCONFIRMED, REMOVED from script |
| 3 | Airlines choose rest-area location; common layout = module in lower deck, space otherwise cargo | simpleflying.com (secondary) + EASA D-04 (c): a CRC may be a removable module in part of a cargo compartment | [Likely] (cargo-module allowance [Certain]) |
| 4 | (Qantas 12 bunks) | secondary | not in script anymore |
| 5 | Other airlines place rest areas on other decks; sources disagree (Emirates) | simpleflying.com/crew-rest-sleep-long-haul-emirates-airbus-a380-flights/ vs other Simple Flying page | [Certain that sources disagree]; Emirates location NOT stated in script |
| 6 | Pilots: separate rest area, often near the cockpit | Simple Flying / Executive Traveller summaries; behind-the-cockpit location varies by airline | [Likely]; script says "often" |
| 7 | Certified max 853 passengers | airbus.com/en/products-services/commercial-aircraft/passenger-aircraft/a380 | [Certain] |
| 8 | Typical four-class layout 545 seats | Airbus A380 Facts and Figures (airbus.com/sites/g/files/jlcbta136/files/2022-02/Airbus-A380-Facts-and-Figures-February-2022.pdf) | [Likely] snippet |
| 9 | Range about 8,000 nm (14,800 km) with passengers | Airbus A380 product page | [Certain] |
| 10 | Max fuel 320,000 liters (~84,500 US gal, computed 320000/3.785) | Airbus Facts and Figures | [Likely] |
| 11 | Dubai–Auckland: longest A380 nonstop, 14,193 km | aviationweek.com/air-transport/airports-networks/top-ten-farthest-a380-flights-world | [Likely] snippet |
| 12 | Auckland–Dubai scheduled about 17 h 15 min | fortune.com/2016/03/02/emirates-longest-flight/ (and others in results) | [Likely]; 2016 schedule, may have changed |
| 13 | Qantas Sydney–Dallas about 16 h 50 min–16 h 55 min | traveller.com.au / businesstraveller.com ten-world's-longest-flights (search summary) | [Likely]; script says "close to seventeen hours" |
| 14 | EASA SC D-04 (A380-800, CRI D4 Issue 4, pp.1-8), read by the owner: CRC not occupied during taxi/takeoff/landing (flight crew rest per SC 20); note: "Cabin Crew Rest Compartments shall not be occupied for Taxi, Take off and Landing"; in flight occupancy limited to total bunks/seats installed; approved seat/berth each; >=2 emergency evacuation routes to passenger decks; may be removable module in cargo compartment (exit must not need cargo entry); two-way voice comms with flight deck and FA stations; filtered PA; emergency alarm; smoke/fire detection; supplemental oxygen >=2 masks per seat/berth + warning before cabin altitude exceeds 15,000 ft; berth belts with placard; extinguisher, breathing equipment, flashlight; FCRC in TT&L only in approved seats, flight crew the captain judges able to evacuate quickly | EASA CRI D4 Issue 4 | [Certain] |
| 15 | (FDP numbers / augmented crew / class 1 definition / circadian FAQ) | EASA FTL, snippet only | [Likely]; numbers (16 h/17 h) and circadian claim REMOVED from script; script only says extra pilots exist and that a legal maximum duty period depends on extra crew and rest facility quality |
| 16 | (FDP numbers / augmented crew / class 1 definition / circadian FAQ) | EASA FTL, snippet only | [Likely]; numbers (16 h/17 h) and circadian claim REMOVED from script; script only says extra pilots exist and that a legal maximum duty period depends on extra crew and rest facility quality |
| 17 | (FDP numbers / augmented crew / class 1 definition / circadian FAQ) | EASA FTL, snippet only | [Likely]; numbers (16 h/17 h) and circadian claim REMOVED from script; script only says extra pilots exist and that a legal maximum duty period depends on extra crew and rest facility quality |
| 18 | (FDP numbers / augmented crew / class 1 definition / circadian FAQ) | EASA FTL, snippet only | [Likely]; numbers (16 h/17 h) and circadian claim REMOVED from script; script only says extra pilots exist and that a legal maximum duty period depends on extra crew and rest facility quality |
| 19 | (FDP numbers / augmented crew / class 1 definition / circadian FAQ) | EASA FTL, snippet only | [Likely]; numbers (16 h/17 h) and circadian claim REMOVED from script; script only says extra pilots exist and that a legal maximum duty period depends on extra crew and rest facility quality |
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


## Update 2026-12-02
D-04 text confirmed by the owner (item 14, [Certain]). Script patched: Airbus-story and Qantas claims removed; FDP numbers removed; new content from D-04. Remaining [Likely] in script: Airbus product-page numbers (853 seats, 545 typical, 8,000 nm, 320,000 L; read as snippets), route times (Aviation Week, Fortune 2016 schedule, Qantas ~17 h), "extra pilots on long flights" (general), "pilot rest often near cockpit" removed (now says depends on airline).
