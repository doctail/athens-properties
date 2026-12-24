# Palermo, ricerca (24/12/2026). vidIQ: 0 crediti (citta' decisa dal proprietario). Nessun build, nessun GO.

## Regia (preset story_first, come Genova v5)
- 660 s; si parte dall'anno di fondazione (niente "oggi" + riavvolgimento), niente notte.
- Camera `orbit_high` + `c_path`/`alt_path` per la citta' che cresce; opt-in Genova: `orbit.horizon` (viste basse con orizzonte e cielo), `orbit.hero` (monumenti), `lm_recap`; DEM (Conca d'Oro, Monte Pellegrino).
- Schede compatte: la prima entro 5 s con y = anno di partenza; vuoti <= 10 s; almeno 1/3 con kind people/food/legend/sport/saying/tradition; >= 4 capitoli; recap 20 s.
- Gate: view_gate, regia_check, LIGHT con overlay (qa_light). Render: tutti i fotogrammi. Colori naturali. Copertina un solo fotogramma.
- Titolo proposto: "Palermo: A Port City That Buried Its Rivers | 2,700 Years in a 3D Timelapse" (+ italiano).

## Dati (verificato 24/12)
- Comune di Palermo, RNC 2010 (https://opendata.comune.palermo.it/opendata-dataset.php?dataset=365), in `data_palermo_src/rnc2010_palermo.zip`. `newedi.csv`: 63.519 edifici, punto UTM33 (EPSG:32633), `ANNI_EPOCA` in 9 classi (fino al 1918, poi 1919-45 ... dal 2006).
- Con epoca: 66,8% del comune; 61% entro 3 km dai Quattro Canti; 46% entro 1 km. Il resto da stimare dai vicini / per zona.
- Limiti: sono punti (le sagome vengono da OSM, download.openstreetmap.fr); "fino al 1918" e' una classe sola (3.241 edifici), quindi 2.600 anni su 2.700 sono ricostruzione in `history`: Paleapoli/Neapoli lungo il Cassaro tra Kemonia e Papireto; Kalsa araba; porto antico; mura; Castello a Mare; bombe 1943.
- Mappe per la citta' antica (da georeferenziare, non scaricate): PPE centro storico su geocatalog.comune.palermo.it (ha risposto 403 alla ricerca API).

## Schede candidate (da verificare una per una prima della story; * = kind umano)
| anno | scheda | fonte |
|---|---|---|
| -734/-600 | Ziz fenicia tra due fiumi (data discussa: 734 o VII sec.) | S1 S3 |
| -254 | Roma prende la citta' | S1 |
| 831 | Conquista araba, capitale dell'emirato; Kalsa sede degli emiri | S1 |
| IX-XI* | Vucciria: nome dal francese boucherie (origine del mercato "araba": debole) | S8 |
| 1072 | Normanni, capitale dell'isola | S1 |
| 1130-40 | Ruggero II, Cappella Palatina | S4 |
| 1185 | Cattedrale | S4 (una fonte, verificare) |
| 1282* | Vespri siciliani | verificare |
| ~1230* | Scuola siciliana di Federico II | verificare |
| <1492* | Pane ca' meusa, comunita' ebraica (tradizione) | S8 |
| 1557 | Alluvione del Kemonia | S5 (numero vittime da verificare) |
| 1567 | Il Cassaro diventa via Toledo | S4 |
| 1575 | Nuovo molo, il porto si sposta a nord | S6 |
| 1591 | Interrato il porto antico | S5 |
| 1599-1601 | Via Maqueda (date discordanti) | S4 |
| 1609-20 | Quattro Canti | S4 |
| 1624* | Peste, ossa di santa Rosalia, Festino (morti: 10K o 30K) | S7 |
| 1861 | 199.911 abitanti | S9 |
| 1891* | Esposizione Nazionale, i Florio | S10 |
| 1897 | Teatro Massimo | S10 |
| 1906* | Targa Florio (sulle Madonie) | S11 |
| XX* | Franca Florio ritratta da Boldini | S10 |
| 1943 | Bombardamenti sul centro e porto | S2 |
| 1950-70 | Sacco di Palermo; +100.000 abitanti 1951-61 | S12 |
| XX* | Genio di Palermo, patrono laico | S13 |
| XX* | Sfincione; Guttuso, "La Vucciria" | S8 |
Mancano: Palermo calcio, Zisa (fonte), Monreale (fuori citta'), popolazioni medievali/moderne (fonti deboli).

## Fonti
S1 https://en.wikipedia.org/wiki/History_of_Palermo
S2 https://en.wikipedia.org/wiki/Bombing_of_Palermo_in_World_War_II
S3 https://en.wikipedia.org/wiki/Timeline_of_Palermo
S4 https://en.wikipedia.org/wiki/Cassaro,_Palermo ; https://en.wikipedia.org/wiki/Via_Maqueda ; https://www.unipa.it/Palermo-tra-storia-e-monumenti/
S5 https://it.wikipedia.org/wiki/Kemonia ; https://it.wikipedia.org/wiki/Papireto
S6 http://www.adsppalermo.it/it/palermo-storia-del-porto
S7 https://it.wikipedia.org/wiki/Peste_di_Palermo_del_1624-25
S8 https://www.baglioridisicilia.com/it/mercati-storici-di-palermo-cibo-di-strada
S9 https://www.tuttitalia.it/sicilia/81-palermo/statistiche/censimenti-popolazione/
S10 https://en.wikipedia.org/wiki/Ignazio_Florio_Jr. ; https://en.wikipedia.org/wiki/Franca_Florio
S11 https://en.wikipedia.org/wiki/Targa_Florio
S12 https://en.wikipedia.org/wiki/Sack_of_Palermo
S13 https://en.wikipedia.org/wiki/Genius_of_Palermo
