# Diagnosi: 74,28 s a fotogramma (A40, bpy 5.3, Cycles OPTIX, commit c8e1878)

Esito: il costo e' quasi tutto campionamento Cycles. Ogni pixel riceve tutti i 768 campioni, perche' il volume
volumetrico non lascia mai scendere il rumore sotto la soglia 0.008. I costi fissi contano poco su 74 s, ma diventano decisivi con un budget di 2,5 s.

1. [Certain] Il tempo misurato e' quello di `bpy.ops.render.render()` (sincronizzazione + rendering + denoise + scrittura PNG).
   Il valore e' costante (74,27-74,30) su inquadrature molto diverse (macro, largo, ECU): non e' il contenuto a decidere il tempo,
   ma un numero fisso di campioni. Con il campionamento adattivo che funziona, macro e cielo durerebbero tempi diversi.
2. [Likely] Il campionamento adattivo non si ferma mai: il volume dei god-ray (scatola 26x22x7 m attorno all'azione, camera
   DENTRO il volume, step_rate 2, fino a 256 passi, luce campionata a ogni passo) e i 6 pannelli di foschia trasparenti
   (fino a 16 rimbalzi trasparenti) producono rumore ovunque -> 768 campioni su 2,07 M pixel = 1,59 G campioni per fotogramma.
   Resa: 21 M campioni/s, bassa per una A40 ma tipica con la diffusione nel volume e la profondita' di campo.
3. [Certain] "gpu in uso: 0 %" non prova niente: `nvidia-smi` veniva letto una sola volta, DOPO la fine del fotogramma 2,
   cioe' nell'intervallo tra due render. I 2787 MiB occupati sono il contesto OptiX e la scena sulla GPU.
   [Likely] il render era davvero sulla GPU: in CPU lo stesso fotogramma costerebbe oltre 1000 s (stima dalla misura locale:
   216x384 a 8 campioni = 1,8 s su 4 core, x2400 per 1080x1920 a 768 campioni, diviso per circa 4 per la CPU del pod).
4. [Certain] `device_test` gira una sola volta (non a ogni fotogramma); `persistent_data` e' attivo.
5. [Likely] Costi fissi a fotogramma, piccoli rispetto a 74 s ma non rispetto al budget: lettura e upload della texture di Nico
   (sprite fino a 4200 px, PNG riletto a ogni fotogramma), PNG a 1080x1920 con compressione 15 (circa 0,3-0,5 s),
   denoise OptiX (circa 0,1-0,2 s), aggiornamento di 7000 coriandoli in Python (circa 0,05 s).
   Fuori dal render: sprite cairosvg 1600/4200 px in circa 3 minuti; si puo' renderli alla misura che serve sullo schermo.
6. [Certain] Il rapporto tra pixel conta: 1080x1920 = 4 volte 540x960. A parita' di impostazioni il tempo scala circa con
   pixel x campioni.

Per arrivare a 2,5 s/fotogramma serve un fattore di circa 30-40:
- campioni 768 -> 32-64, con denoise OptiX guidato da albedo e normali (x12-24);
- niente volume: god-ray in post (sfocatura radiale dal sole sullo schermo) e profondita' di campo della camera
  (gratis in Cycles/EEVEE) (x2-4 [Guessing]);
- EEVEE su GPU (EGL headless) dove disponibile: [Guessing] 0,3-1 s a fotogramma;
- rendering sparso nelle inquadrature lente (1 fotogramma ogni N, intermedi ricostruiti con la mappa di profondita'):
  meno fotogrammi da renderizzare.
Il meccanismo che misura e' `pod_bench.sh`: tempo per fotogramma, uso GPU letto ogni secondo, scelta automatica del preset.
