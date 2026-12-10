# Where Does $100 of Groceries Actually Go? (Nico, economy reel 1, slug grocery-100)

Format: vertical reel/Short 1080x1920, 24 fps, ~50 s. Niche: everyday American economy, mechanism + numbers (studio/character/RICERCA_NICCHIA_USA_STRUTTURATA.md).
Tone: neutral, no blame, no politics: we follow the dollar, we accuse nobody. Every number: SOURCES.md (USDA ERS Food Dollar).
Cast: **Nico** (the viewer inside the story) + 3 small figurines in Nico's style (studio/character/sheets/grocery_cast_sheet.png):
**Rosa** the cashier, **Walt** the farmer, **Dee** the trucker.
Sets (3 of max 3): supermarket checkout · farm (field + barn) · road (truck, food plant, diner).
The $100 IS the scene: 100 gold coins on the checkout belt that physically split, fly and stack under 3D number signs.

## Voice (narrator, American English, Piper en_US-ryan-high, voice.json)
Spoken amounts are written out for Piper; captions show the digits ($18.90 etc.) via `cap_merge` in shots.json. Final lines = `voice.json`.

| # | line | step / picture |
|---|---|---|
| 1 | Where does a hundred dollars of groceries actually go? | HOOK 0-2 s: macro on 100 coins on the belt, register screen $100.00 |
| 2 | Let's follow every dollar. | Nico at the checkout |
| 3 | A hundred dollars leaves your card. | STEP 1 ($100): coins slide into the register |
| 4 | First stop: the farm. | whip to the farm |
| 5 | Farms get eighteen dollars and ninety cents. | STEP 2 ($18.90): 19 coins fly to Walt's crate, 3D sign "$18.90" |
| 6 | That's USDA data, from 2025. | sign "USDA 2025" on the barn |
| 7 | So where's the other eighty-one dollars and ten cents? | STEP 3 ($81.10): the big pile, sign "$81.10" |
| 8 | Everything after the farm: | truck drives out |
| 9 | processing, trucking, storage, wholesale, and the store. | road: food plant, truck, warehouse, store (one word each = one place) |
| 10 | In 2023, processing alone took twenty-six dollars and sixty cents. | STEP 4 ($26.60): coins pour into the food plant, bar grows over the farm bar |
| 11 | That's more than the farm got. | two 3D bars side by side, the plant bar taller |
| 12 | Every truck, warehouse and shelf takes its slice. | Dee the trucker, coins peel off |
| 13 | Now the twist. | white flash |
| 14 | Spend the same hundred dollars at a restaurant... | TWIST: the diner, 100 coins on the table |
| 15 | and farms get just seven dollars and fifty cents. | only 8 coins roll to the farm sign "$7.50"; 92 go into the diner |
| 16 | The rest pays for cooking and serving it. | Nico at the diner, plate |
| 17 | So: how much did you think farms got? | Nico points at the camera |
| 18 | Comment your guess below! | CTA: comment box in the world types "I guessed $50" |

## Editor pass (what was cut and why)
- Cut "the supermarket keeps only 1-2 cents": industry figure (FMI), not federal, and the FAH retail share was not verifiable -> no number for the store.
- Cut the store/wholesale/transport cents (28.5 / 11.7 / 6.5): the extract did not say which column they belong to -> [non verificato].
- Cut wages (cashier $14.99/h, trucker $57,440): true (BLS) but they do not follow the dollar; they would turn the reel into a list.
- Cut the all-food 12.6 cents: it includes restaurants; mixing it with groceries would mislead. Restaurants come back only as the twist, with their own number (7.5).
- Cut any "who is guilty" line (greed, big stores, middlemen): the mechanism is the point; every step is a job someone does.
- Kept the years on screen and in the voice (2025, 2023) because the two numbers come from different years.

## Steps (one number each) and twist
$100 (register) -> $18.90 to farms (2025) -> $81.10 for everything after the farm (2025) -> $26.60 processing alone (2023) ->
TWIST at a restaurant: $7.50 to farms (2025) -> CTA: comment your guess (the box writes "I guessed $50").
