# rea-video (JuneYaooo/rea-video) — valutazione 01/12/2026

Installata come plugin in `.claude/settings.json` (skill). La CLI va installata a ogni sessione cloud:
`git clone --depth 1 https://github.com/JuneYaooo/rea-video && python3 -m venv .venv && .venv/bin/pip install -e "rea-video[ocr]"` (~2 min, ffmpeg già presente).

## Test: short Dave `ep01/shorts/s4-asteroid.mp4` (15,7 s, verità nota)
Verità: 11 frasi = immagini statiche Google Flow + zoom/pan, voce TTS, didascalie/badge/hook disegnati in codice.
Senza VLM (solo statistiche dei pixel), 90 s su CPU:
- Tipo di immagine: SBAGLIATO in 10 shot su 11 (dice AI video / 3D / code render; giusto solo 1 "still + pan/zoom"). Confidenza 0,53, lo ammette da sola.
- Packaging: GIUSTO. Hook "66 MILLION YEARS AGO", badge "10 KM WIDE", parole chiave, timeline sottotitoli (.ass), voce TTS, SFX su comparsa testi.
- Tagli: 11 shot = 11 frasi, corretto.

## Giudizio
- Utile per: smontare video concorrenti/outlier (struttura, ritmo tagli, sottotitoli, hook, SFX, stems voce/musica) → alimenta reverse-engineer e FORMULA.
- Inutile senza occhi: la classificazione "come è fatta l'immagine" richiede VLM (GEMINI_API_KEY) oppure il passo `review` fatto dall'agente che guarda i frame (costa token immagine).
- Non serve sui nostri video (li conosciamo già). Non scarica da YouTube: serve il file mp4.
- Parti a pagamento (capsule-cinema, ChatCut sponsor) da ignorare.
