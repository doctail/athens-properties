# Firenze: rifacimento di 4 intervalli del Long. PRONTO, non lanciato: serve il GO scritto della chat.

Commit di render `3a2baa4`, script `go_fix.sh` al commit `252f7cb`. Intervalli (1 = primo fotogramma): 7950-8200, 9950-13430, 13910-14120, 15061-15529 = 4412 fotogrammi 1920x1080, 8 campioni, denoise automatico (OptiX), 3 processi, stessa preparazione dati di `run.sh` (hist_firenze.py rigenerato).
`par_render.sh` e `run.sh full` fanno solo tratti consecutivi: `go_fix.sh` chiama `build_render.py --only` con gli stessi parametri. Uscita: jpg (non mp4), cosi' i fotogrammi nuovi si codificano una volta sola, sul PC.

## Perche' non i 5 intervalli chiesti (8040-8200, 10150-12340, 13000-13290, ...)
Confronto 9bc6424 / 3a2baa4 sugli stessi fotogrammi (CPU, 960x540): con 12340 come fine, da 12341 a 12999 tornava per 27 s il vecchio ghetto (scatola bianca); a 10150 saltava il ghetto (gia' cresciuto da ~10010); a 8040 Ognissanti ruotava in quadro. Allargati: 8040->7950, 10150->9950, 12340+13000-13290 uniti fino a 13430.
Bordi nuovi: 7950, 9950, 13430 senza differenze visibili. Restano piccoli (edifici di ~30-70 px che ruotano: Ognissanti/Sinagoga a 13910, 14120, 15061, 15529); fuori dagli intervalli resta il vecchio orientamento. Lo stadio non e' mai in quadro fuori dagli intervalli.

## Pod nuovo A40 (RAM >= 30 GB, disco >= 30 GB), una riga
```
mkdir -p /workspace && cd /workspace && { [ -d city3d ] || git clone -q https://github.com/doctail/city3d; } && git -C city3d fetch -q origin && git -C city3d show 252f7cb:cities/firenze/delivery/go_fix.sh > go_fix.sh && bash go_fix.sh
```
`STOP` se la GPU non e' una A40 con cuInit = 0; `lanciato` solo se il processo esiste, altrimenti `ERRORE: non partito`. Ripresa: stessa riga.

## Banner (dopo 5 min)
```
cd /workspace/city3d; pgrep -af job_fix; grep -aE "VERSIONE|fotogrammi|uso:|RENDER|STOP|ERRORE|rror" full.log | cut -c1-200; nvidia-smi --query-gpu=memory.used,utilization.gpu --format=csv,noheader
```
Attesi: `VERSIONE: 3a2baa4`, `uso: OPTIX`, `RENDER fix: 4412 fotogrammi, 3 processi, dispositivo OPTIX`.

## Avanzamento (si ferma da solo)
```
bash /workspace/avanza.sh
```
Se un processo muore per memoria: rilanciare la riga del GO (riprende).

## Spegnere il pod SOLO quando
`full.log` finisce con `=== TUTTO FINITO` e `/workspace/city3d/out/firenze_fix.tar` e' scaricato in C:\Users\farig\Downloads con la stessa dimensione di `ls -l`. Poi Terminate. Dopo: `MONTAGGIO.md`.

## Costo (NON misurato su Firenze)
4412 fotogrammi a 1,0-2,2 s (ipotesi del primo GO) = 1,2-2,7 h, piu' circa 0,5 h di preparazione e scena: 1,7-3,2 h, circa 0,9-1,6 EUR a 0,5 EUR/h.
