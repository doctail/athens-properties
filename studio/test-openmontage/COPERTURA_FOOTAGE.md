# Copertura footage e immagini gratuite (2026-12-07) — costo reale 0

Esito: da questo ambiente si scaricano DAVVERO file solo da 4 fonti: Library of Congress (film + foto + mappe), Met Open Access (oggetti CC0), Wellcome (immagini PDM/CC BY), David Rumsey (mappe, IIIF fino a 3000 px). Internet Archive e Commons danno i metadati ma non i file (proxy / 429). Video storico vero scaricabile = solo LOC.
Misure: 08:41-08:57 UTC, curl/urllib con Range, nessuna chiave, nessuna chiamata a pagamento. Dati grezzi: `artifacts/copertura/` (`misure_fonti.json`, `misure_loc.json`, `temi_campione.json`, `host_raggiungibilita.json`, script `probe.py`, `themes.py`).

## 1. Fonti
| Fonte | Raggiungibile | File veri | Video | Licenza / credito | Limiti, host |
|---|---|---|---|---|---|
| LOC (www.loc.gov + tile.loc.gov) | sì | sì: mp4 e jpg 206 in 0,2-0,5 s [Certain] | sì | film e foto antichi "No known restrictions" per voce [Certain sul campione]; verificare `rights_advisory` per ogni voce | API lenta 3,9-5,1 s a query [Certain] |
| Met Open Access | sì | sì, originali fino a ~1,7 MB [Certain] | no | CC0, credito facoltativo | search solo `/v1.1`, objects e departments solo `/v1` (`/v1.1/objects` = 404) [Certain] |
| Wellcome Collection | sì | sì, IIIF 800 px in 0,5 s [Certain] | no (workType film online = 0) [Certain] | PDM o CC BY (credito obbligatorio per BY) | nessuno visto |
| David Rumsey | sì (www) | sì via IIIF `www.davidrumsey.com/luna/servlet/iiif/...` fino a 3000 px [Certain] | no | CC BY-NC-SA, credito [Likely] (NC: da valutare per YouTube monetizzato) | `media.davidrumsey.com` bloccato dal proxy |
| Internet Archive / Prelinger | metadati sì | NO: file su `dnNNNNNN.us.archive.org` / `iaNNN.us.archive.org` 403 proxy, `iiif.archive.org` 403 [Certain] | sì (solo metadati) | Prelinger con PD mark: 1.876 su 10.580 [Certain] | servono in allowlist `*.us.archive.org` (wildcard: decisione Settings) e `iiif.archive.org` |
| Wikimedia Commons | a fatica | NO: `Special:FilePath` 429 [Certain] | sì (metadati) | varia, BY-SA frequente | 429 envoy, retry-after 11 s; 1 query ogni ~12 s funziona (6 query in 4 min) [Certain] |
| Gallica (BnF) | no | no | — | — | 403 Cloudflare anti-bot (il sito, non il proxy) [Certain] |
| Openverse | no | no | — | — | 429 anonimo, "riprova fra 28.967 s" [Certain] |
| NASA | no | no | — | PD | proxy 403: `images-api.nasa.gov`, `images-assets.nasa.gov` |
| Europeana | no | no | — | — | proxy 403: `api.europeana.eu` (chiave demo `api2demo` gratuita) |
| Smithsonian OA | no | no | — | CC0 | proxy 403: `api.si.edu`, `ids.si.edu` (chiave gratuita api.data.gov) |
| Rijksmuseum | no | no | — | CC0 | proxy 403: `data.rijksmuseum.nl`, `www.rijksmuseum.nl` |
| British Library | no | no | — | — | proxy 403: `www.bl.uk`, `api.bl.uk` |
| NARA | no | no | — | PD | proxy 403: `catalog.archives.gov` (molti film NARA esistono su IA, ma file bloccati) |
| Pexels / Pixabay / Unsplash API / Freesound | sì | serve chiave (401/400) [Certain] | Pexels/Pixabay sì | licenze proprie | nessuna chiave nell'ambiente [Certain] |
| Art Institute Chicago, Cleveland, V&A, NGA, Louvre | no | no | — | spesso CC0 | proxy 403 (`api.artic.edu`, `openaccess-api.clevelandart.org`, `api.vam.ac.uk`, `www.nga.gov`, `collections.louvre.fr`) |

## 2. Copertura per epoca (solo fonti scaricabili)
| Epoca | Cosa c'è, misurato | Giudizio |
|---|---|---|
| Preistoria / Ice Age | Met CC0: "Paleolithic" 34, "Neolithic" 148, "prehistoric" 215, "mammoth" 38 (quasi tutti fuori tema: hotel, sequoie) [Certain]; Wellcome mammoth 8 [Certain] | QUASI NIENTE: solo selci e qualche incisione. Scene di vita = da generare o disegnare in codice |
| Antico (Egitto, Mesopotamia, Grecia, Roma) | Met CC0 con immagine: Egyptian Art 14.520, Greek and Roman 30.639, Ancient West Asian 6.371 [Certain]; Wellcome "Egypt" 664 img [Certain]; LOC foto piramidi 107 [Certain]; Rumsey "Egypt" 4.953, "ancient world" 8.425 mappe [Certain] | BUONO per oggetti e rovine; nessuna scena di eventi o persone in azione |
| Medievale | Met Medieval Art 9.536, Arms and Armor 9.480, "knight" 755, "Viking" 60 [Certain]; Wellcome "plague" 751 img [Certain] | MEDIO: oggetti, armi, stampe; poche scene narrative (danse macabre sì, 5.245 risultati "dance of death" con rumore) |
| Rinascimento / moderno (1450-1800) | Met Drawings and Prints 100.435, European Paintings 2.722 [Certain]; Rumsey 143 mappe "Russia 1812" [Certain] | BUONO: stampe, ritratti, mappe; ricerca Met rumorosa (query "Napoleon" -> Oscar Wilde) |
| 1800-1890 | Met Photographs 27.011 [Certain]; LOC foto per città: New York 155.307, Chicago 22.811, Londra 15.445, Parigi 13.879, Boston 13.767, San Francisco 11.797, Pittsburgh 4.536, Roma 4.354, Atene 1.483 [Certain, conteggi testuali con rumore] | BUONO per foto e mappe di città |
| 1890-1930 film | LOC film per decennio: 1890s 252, 1900s 451, 1910s 200, 1920s 133 [Certain]; LOC film 1890-1930 per città: Washington 704, New York 354, San Francisco 62, Parigi 32, Chicago 23, Pittsburgh 21, Boston 19, Londra 9, Roma 4, Atene 1 [Certain conteggi, Likely metà fuori tema] | UNICO footage vero scaricabile: forte per NY/SF/DC, debole per Europa |
| 1930-1960 film | LOC 1930s 1.101, 1940s 31.655, 1950s 14.305, 1960s 20.826 [Certain], ma il campione "convoy 1939-45" sono interviste del Veterans History Project (talking head 28-62 min) [Certain sul campione, Likely sul totale] | DEBOLE in pratica: il footage d'epoca vero (NARA, Prelinger, newsreel) è su IA = bloccato. IA PD per decennio: 1930s 4.571, 1940s 7.655, 1950s 4.639 [Certain, solo metadati] |
| Dopo 1960 | IA PD 1960s 3.798, 1970s 3.474 (bloccati); LOC poco pubblico dominio [Likely] | NIENTE di scaricabile e libero |

Ledger of Cities (timelapse città): mappe storiche ottime (LOC maps 1500-1900: New York 3.079, Londra 1.245, Parigi 709, Chicago 433, Pittsburgh 65, Roma 72, Atene 49; Rumsey New York 19.546, Londra 27.155, Parigi 24.346, Pittsburgh 1.190 [Certain]); foto d'epoca LOC forti per città USA; film d'epoca solo LOC e solo 1896-1920 per NY/SF/DC; Europa quasi solo mappe e stampe.

## 3. Cinque temi campione (ID veri, in `artifacts/copertura/temi_campione.json`)
1. **Ice Age / "Life 20,000 years ago" (Dave)**: trovati Met 573090 "Denticulated Tool", 573092 "Retouched Levallois Point", 552165 "Levallois Core" (CC0); Wellcome tr9e694m mammut inciso su avorio (PDM); Commons "mammoth" 16.117 file (download 429). Manca: ogni scena di vita, animali, paesaggi glaciali, persone. Serve: immagini generate (Flow, già nel flusso Dave) o grafica in codice.
2. **How Ancient Egypt Became a Superpower (#piano)**: Met 544849 "The Female Pharaoh Hatshepsut", 548358 "Relief of Ramesses IX", 560044 "Scarab of Ramesses II" (CC0, 250 risultati "pharaoh" nel dip. Egizio); LOC 95502862 "Four pyramids of Gizeh" 1906 (No known restrictions), 2016887869 piramidi 1936; Wellcome p2v2x462 "Ancient Memphis" (CC BY); Rumsey 2.022 mappe "Egypt ancient"; LOC film 00694136 "Princess Ali" 1895, 22,4 s (fuori tema). Manca: mappe animate dell'espansione, battaglie, scene di corte. Serve: mappe in codice (geo_build/board_render) su base Rumsey.
3. **How the Black Death Changed European Society (#43)**: Met 334871 "The Dance of Death" XVI sec., 361653/361656 "Dance of Death" (CC0); Wellcome 751 immagini "plague" (molte su Bombay 1896: fuori epoca); Rumsey solo 8 per "Europe 1350". Manca: mappa del contagio 1347-51, città medievali. Serve: mappa in codice + stampe Met.
4. **Why Napoleon's Grand Army Collapsed (#55)**: Met 186741 "Retreat from Moscow, 1812" (CC0); Rumsey 143 mappe "Russia 1812" (es. "Map of part of Russia to illustrate the campaign"); Wellcome a6xcw6rt "Napoleon's toothbrush" (CC BY); LOC film mp73112700 "Napoleon" 1909, 896 s (film in costume). Ricerca Met "Napoleon" rumorosa (primi 3 = Oscar Wilde). Manca: grafico Minard animato (si fa in codice), ritratti puliti (Met ne ha, va curata la query).
5. **How the Allies Won the Battle of the Atlantic (#87)**: LOC foto 2024665929 "Atlantic convoy" 1942, 2017877198 "Convoy crossing the Atlantic" 1942 (13 risultati); LOC film = solo interviste veterani (afc2001001.03055, 3.720 s); IA 334 film convoy/U-boat (es. gov.archives.arc.2871, Conquerb1943) ma file bloccati; Commons 9 video (download 429). Manca: footage navale WWII scaricabile. Serve: allowlist `*.us.archive.org` + `iiif.archive.org`, oppure `catalog.archives.gov`.

## 4. Raccomandazione
1. Automatizzare oggi, gratis: immagini Met (CC0, veloci, già in `met_fetch.py`), Wellcome (IIIF), mappe Rumsey via IIIF `www.davidrumsey.com` e LOC maps, foto e film LOC da `tile.loc.gov`.
2. LOC è l'unico video storico vero: buono per 1896-1920 (NY, SF, Washington), debole per Europa e per 1930-60 (rumore delle interviste: filtrare `afc2001001`).
3. Antico/medievale (Collage, Dave): solo oggetti e stampe statiche; la catena funziona per un collage "oggetti + mappe + callout", non per scene narrative.
4. Ice Age e preistoria: nessuna fonte libera utile; restano immagini generate (Flow, dal proprietario) o grafica in codice.
5. WWII e 1930-60: footage esiste (IA/NARA/Prelinger) ma non si scarica. Allargare la rete serve: `*.us.archive.org` + `iiif.archive.org` (decisione Settings, wildcard), `catalog.archives.gov`, `images-assets.nasa.gov`.
6. Commons: solo metadati e ricerca mirata a 1 query ogni 12 s; download 429: non usarlo in catena.
7. Altre fonti CC0 grandi (Smithsonian, Rijksmuseum, Art Institute, Cleveland, Europeana) bloccate dal proxy: aggiungerle darebbe molta copertura antica/moderna gratis.
8. Pexels/Pixabay: servono chiavi gratuite del proprietario; danno solo stock moderno, utile poco per la storia.
9. Rumsey ha licenza NC [Likely]: verificare prima di usare su canale monetizzato.
10. La ricerca dei musei è rumorosa: serve sempre una QA visiva dell'agente sull'immagine scaricata (come da regola).
