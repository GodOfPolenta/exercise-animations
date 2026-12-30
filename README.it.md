# Animazioni di esercizi

*[English](README.md)*

Animazioni in ciclo di 171 esercizi da palestra, davanti e dietro, con i muscoli al lavoro
colorati. Due stili con gli stessi movimenti: una figura in 3D e un disegno da libro di
anatomia. Ci sono anche gli script che le producono, quindi puoi cambiare un esercizio o
disegnare la tua attrezzatura.

Il gruppo mostra l'attrezzatura di una palestra in casa: rack, panca regolabile, bilanciere,
manubri, lat machine con puleggia bassa, jammer arms, landmine, stazione per dip, anelli, vogatore, tapis
roulant. Ci sono anche le macchine delle palestre: leg press, chest e shoulder press, rematori, leg
extension e leg curl, abductor e adductor, pec deck, hack squat, calf, cyclette, ellittica e scala a gradini. Non mancano gli esercizi con elastico e a corpo libero. È nato per [liftTracker](https://github.com/PolentaLabs/liftTracker), un diario di
allenamento da installare sul proprio server, e funziona in qualsiasi altro progetto. Se ti
serve un altro esercizio o un'altra macchina, [chiedilo qui](https://github.com/PolentaLabs/exercise-animations/issues/new/choose).

- `animations/`: stile disegnato, WebP animati da 560 px con sfondo trasparente, pensati per
  un fondo chiaro. In `animations/3d/` gli stessi file in 3D,
  in `animations/3d-woman/` con la donna.
- `animations/index.json`: nomi, lato da mostrare per primo, attrezzi e muscoli di ogni esercizio.
- `icons/`: un'immagine ferma per esercizio, 384 px; in `icons-woman/` con la donna.
- `figure/`: la figura in piedi per una mappa dei muscoli, uomo e donna in 3D e uomo disegnato.
- `docs/quality.md`: stile, limiti e revisioni che ogni animazione deve superare (in inglese).
- `docs/reviewers.md` e `docs/checks.md`: le domande di ogni revisore e le verifiche superate da ogni esercizio (in inglese).
- `source/`: gli script ([come si usano](source/README.md), in inglese).

Per cambiare un esercizio: modifica il movimento in `source/`, lancia
`python source/make.py <id> --again`, poi `python tools/check.py`, e apri una pull request.

Licenza: [GNU AGPL v3.0 o successive](LICENSE), per gli script e per le immagini. Il corpo
parte dalla rete di [MakeHuman](https://github.com/makehumancommunity/mpfb2), che è
[CC0](source/makehuman/LICENSE.md). Il resto è di questo progetto, fatto con un assistente AI.
