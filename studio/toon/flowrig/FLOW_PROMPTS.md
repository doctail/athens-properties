# Flow: schede di movimento di Dave (pezzi per il pupazzo cut-out)

Come usarle
- Allega SEMPRE il model sheet di Dave (`studio/assets/dave-model-sheet.jpg`) come riferimento in ogni generazione.
- Una scheda per generazione (4 generazioni). Genera 3-4 varianti di ognuna e scegli la migliore: se i pezzi hanno proporzioni diverse tra una scheda e l'altra, il pupazzo non si monta bene. Per questo, dopo la scheda A, allega anche la scheda A scelta come riferimento nelle altre.
- Sfondo magenta piatto (#FF00FF), nessun ombra a terra, nessun gradiente.
- Dammi le schede come immagini: le ritaglio io (`split_parts.py`) e monto le giunture con il ginocchio.

## Regole comuni (incollale in cima a OGNI prompt)

```
Style reference: the attached Dave model sheet (same character, same flat cartoon style, same warm outline color, same line weight everywhere, same colors, flat fills with at most one soft shade tone). Background: perfectly flat solid magenta #FF00FF, no shadows, no ground, no gradients, no text, no labels.
This is a CUT-OUT PUPPET PART SHEET for 2D animation (like a Spine/Rive rig). Every body part is drawn as a SEPARATE, fully finished, isolated piece, laid out in a clean grid with wide magenta gaps so no two pieces touch or overlap. Every piece is drawn straight and neutral (limbs straight, not bent), complete and uncropped, with the same outline all the way around.
JOINT RULE: every end of a limb piece that connects to another piece (shoulder end, elbow end, wrist end, hip end, knee end, ankle end, neck end, waist end) is a fully drawn ROUNDED CAP with its own outline, and the piece extends about 10 percent beyond the joint so that a neighbouring piece can overlap it cleanly when rotated. Do not draw bent knees or bent elbows inside a single piece. Do not draw the parts attached to each other.
All pieces on this sheet are at the SAME SCALE as each other and as the other sheets of this character: character total height about 7.5 heads tall when assembled.
```

## Scheda A: corpo di FRONTE (frontale), con ginocchia e colonna

```
[COMMON RULES above]
Sheet A: Dave FRONT VIEW body parts. Separate pieces, each isolated:
1. HEAD with short neck (neutral closed-mouth face, eyes open), one piece.
2. UPPER TORSO / CHEST: the yellow hoodie from the neck opening down to the waist, with hood, drawstrings and the top half of the kangaroo pocket. No arms. Bottom edge is a straight cut with a rounded overlap tab (the waist joint).
3. PELVIS / LOWER TORSO: hoodie hem plus the top of the jeans (belt line to crotch), no legs. Top edge has an overlap tab so it can sit under the chest piece.
4. UPPER ARM LEFT and UPPER ARM RIGHT: the hoodie sleeve from the shoulder to the elbow, rounded cap at both ends, two separate pieces (mirror images are fine, but draw both).
5. FOREARM + HAND LEFT and RIGHT: sleeve with cuff from elbow to wrist, rounded cap at the elbow end, hand attached to the forearm in a relaxed open pose, two separate pieces.
6. THIGH LEFT and THIGH RIGHT: jeans from hip to knee, rounded cap at both ends, two separate pieces.
7. SHIN + SHOE LEFT and SHIN + SHOE RIGHT: jeans from the knee down to the white sneaker, rounded cap at the knee end, shoe front view, two separate pieces.
Everything in a tidy grid. Make the limbs thick enough to read at small size (thigh and upper arm about 0.6 of the head width).
```

## Scheda B: corpo di PROFILO (lato destro) per camminata e accovacciata

```
[COMMON RULES above]
Sheet B: Dave SIDE VIEW (facing right) body parts, same scale and style as sheet A. Separate pieces:
1. HEAD in perfect profile facing right with neck (neutral mouth).
2. CHEST in side view (hoodie, hood hanging behind the neck, one drawstring), overlap tab at the waist.
3. PELVIS in side view (hoodie hem and the top of the jeans) with an overlap tab at the top.
4. NEAR UPPER ARM and FAR UPPER ARM (far one slightly darker), sleeve shoulder-to-elbow, rounded caps.
5. NEAR FOREARM+HAND and FAR FOREARM+HAND, side view, relaxed fingers.
6. NEAR THIGH and FAR THIGH, jeans hip to knee, rounded caps at both ends.
7. NEAR SHIN+SHOE and FAR SHIN+SHOE, side view of the sneaker pointing right, rounded cap at the knee end.
Also add, as separate pieces: a FOOT-FLAT shoe pose and a FOOT-TOE-UP shoe pose of the same sneaker, so the foot can show a step.
```

## Scheda C: teste ed espressioni (tutte con collo)

```
[COMMON RULES above]
Sheet C: Dave HEADS ONLY, each with the same short neck, same size, same position of the neck bottom so any head can be swapped on the same body. 16 heads in a 4x4 grid, each separate:
Row 1 (front view): neutral, smile with open eyes, eyes closed, big surprise (mouth open, eyes wide).
Row 2 (front view): sad / defeated (eyes down), shivering (teeth clenched, eyes squeezed), happy laugh, sniffing (nose wrinkled, eyes closed).
Row 3 (three-quarter view facing LEFT): neutral, surprised, smiling, looking down.
Row 4 (three-quarter view facing RIGHT): neutral, surprised, smiling, looking down.
Same hair, stubble and ears on every head; hair is one solid mass that does not change shape between heads.
```

## Scheda D: mani e oggetti

```
[COMMON RULES above]
Sheet D: HANDS and PROPS, each separate and isolated, same scale as the other sheets.
Hands (each as a single piece with a short piece of sleeve cuff, wrist end open and rounded): open palm facing viewer, fist, relaxed hanging hand, pointing finger, open palm facing up, hand holding an object (a thin cylinder grip), hand gripping a bone, hand holding a magnifying glass, hand held near the face with flat fingers (sniffing), two hands-together warming pose. Draw LEFT and RIGHT versions of each.
Props: one large animal bone, one burnt black bone, one magnifying glass (handle and lens separate), one small piece of charcoal.
```

## Dopo la generazione

Mandami le schede (A, B, C, D). Io:
1. ritaglio i pezzi (`split_parts.py`) e metto i perni su spalla, gomito, polso, anca, ginocchio, caviglia, vita, collo;
2. rifaccio il pupazzo con ginocchio e colonna, così può accovacciarsi, camminare di profilo, girare la testa;
3. riparto dalla scena 1 e animo con tempi e pose chiave, scena per scena.
