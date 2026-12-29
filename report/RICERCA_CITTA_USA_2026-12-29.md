# Citta' USA per Timelapse Cities: ricerca del 29/12/2026

Ordine del proprietario: Boston in questa chat; San Francisco e Chicago in altre 2 chat separate.

## Dati anno di costruzione (misurati) [Certain]

| Citta' | Con anno | Fonte | Limiti |
|---|---|---|---|
| San Francisco | 97% (199.321 / 204.444 particelle edificate) | `data.sf.gov` `wv5m-vpq2`, roll 2025, campo `year_property_built` | 21.123 prima del 1906; picco sul 1900 (13.992), probabile valore di comodo |
| Boston | 95% (85.286 / 89.410); centro 92% (15.460 / 16.805) | `data.boston.gov` Property Assessment FY2026, resource `ee73430d-96c0-423e-ad21-c4cfb54c8961`, campo `YR_BUILT` | 17.685 prima del 1900, solo 22 prima del 1800; picco sul 1900 |
| Chicago | 54% (446.685 / 820.606); centro 5 km 53% | `data.cityofchicago.org` `syp8-uezg` (sagome), campo `year_built` | 0 = mancante |

- "Edificata" = valore del fabbricato > 0. Centro Boston = CAP 02108-02111, 02113, 02114, 02116, 02118, 02129, 02128, 02210. Centro Chicago = 5 km da 41.8819,-87.6278.
- Boston e SF contano particelle, Chicago conta sagome.
- Unione anno-sagoma: SF `ynuv-fyni` (campo `mblr` = block-lot) [Likely]; Boston: VERIFICATA, vedi sotto; Chicago: l'anno e' gia' sulla sagoma. Cook County Assessor (per riempire Chicago) NON verificato.
- Citta' delle origini (prima del 1800-1850; SF prima del 1906): va ricostruita, i dati non bastano [Likely].
- `data.sfgov.org` reindirizza a `data.sf.gov`. `datastore_search_sql` di Boston risponde 403: scaricare il CSV (80 MB).

## Concorrenza YouTube (vidIQ, 25 risultati per citta') [Certain sui numeri]

| Citta' | Video forti (views, canale, data) | Dal 1/11 il migliore |
|---|---|---|
| Boston | nessun Long forte; max un Short da 24K (Hypnotic Histories, 15/5) | 842 |
| San Francisco | Fixed-camera 1,09M (Restored Timeline, 29/4); 421K (Mapnificent, 14/10); 189K (Latos, 28/10) | 1.888 |
| Chicago | 188K (Cornerstone Timelapse, 2/10) | 1.259 |

Altre: LA 313K/235K e Seattle 285K (ottobre); Detroit presa (Cornerstone 18K, 21/11); St. Louis 129K (DataShark, 20/10); Miami 456K (Latos, 21/10), Cornerstone 8,8K (13/11). Filadelfia, New Orleans, Portland, Denver gia' prese (ricerca 22/12).

## Canale oggi
Timelapse Cities, 12 iscritti: New York 142 e 181 views, Pittsburgh 20, Copenaghen 1.263. La citta' da sola non risolve la distribuzione.

## Per le chat di San Francisco e Chicago
- Il lavoro si fa in `doctail/city3d` (`HANDOFF_TIMELAPSE_CITIES_2026-12-15.md`); valgono le regole del CLAUDE.md di athens-properties.
- Gli host dei portali sono aperti nell'ambiente `athens-properties`, NON verificati nell'ambiente `city3d`.
- Ogni chat su un ramo suo, file solo in `cities/<citta>/`; le modifiche al `kit/` si uniscono a `main` una alla volta.

## Boston: unione sagome-anno VERIFICATA (29/12) [Certain]
- Sagome: `data.boston.gov` `boston-buildings-with-roof-breaks` (GeoJSON, 128.608, altezza `BLDG_HGT_2010`, senza ID particella).
- Particelle: `parcels-2025` (GeoJSON, 98.829, chiave `MAP_PAR_ID` = `GIS_ID` del CSV catastale).
- Unione spaziale (punto della sagoma dentro la particella): 124.372 sagome con anno su 128.608 (97%); 24.187 prima del 1900.
- Le altezze sono del 2010: gli edifici piu' recenti vanno controllati a parte [Likely].
