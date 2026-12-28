# TimeBeeper

Timer per la gestione di intervalli di lavoro e pause con segnali sonori e progress bar.

---

## Avvio

**Windows:**
```bash
python timebeeper.py
```
oppure tramite il file batch:
```bash
startbeeper.bat
```

**Linux / macOS:**
```bash
chmod +x startbeeper.sh
./startbeeper.sh
```

---

## Configurazione iniziale

Al primo avvio il programma entra automaticamente in configurazione e chiede:

| Parametro | Default |
|---|---|
| Nome utente | — |
| Ora inizio lavoro | 08:30 |
| Ora fine lavoro | 16:30 |
| Intervallo di lavoro (minuti) | 40 |
| Durata pausa (minuti) | 15 |

I valori vengono salvati in `config.json` e ricaricati agli avvii successivi.

Agli avvii successivi il programma mostra `Buongiorno [Nome]!` e chiede:

```
[P]arti o [C]onfigura?
```

- Premi Invio per partire direttamente con i valori salvati.
- Digita `C` per andare direttamente alla configurazione.

Il nome utente viene capitalizzato automaticamente (es. `mario` → `Mario`).

Gli orari si possono inserire nei formati `HH:MM`, `HH.MM` o `HH` (es. `8`, `8.30`, `08:30`).

Dopo ogni inserimento viene riprodotto un suono di anteprima per confermare la scelta.

---

## Funzionamento

- Il programma alterna automaticamente cicli di **lavoro** e **pausa** per tutta la giornata lavorativa.
- Una **progress bar** mostra l'avanzamento del ciclo corrente:
  - 🔵 **Azzurra** durante il lavoro
  - 🟢 **Verde** durante la pausa
- La barra mostra percentuale e tempo trascorso nel formato `HH:MM:SS / HH:MM:SS`.
- Un suono distinto segnala l'inizio di ogni ciclo di lavoro e di ogni pausa.
- Al termine dell'orario lavorativo, il programma attende automaticamente l'inizio della giornata successiva.

---

## Suoni personalizzati

Al primo avvio il programma genera automaticamente i suoni di default (`startwork.wav` e `startpause.wav`) nella cartella del programma.

Puoi sostituirli con i tuoi suoni preferiti:

1. Scarica file audio brevi in formato `.wav` da [Freesound.org](https://freesound.org) (filtra per licenza **CC0**) o usa i tuoi.
2. Rinominali e copiali nella cartella del programma:
   - `startwork.wav` — suonato all'inizio di ogni ciclo di lavoro
   - `startpause.wav` — suonato all'inizio di ogni pausa
3. Al prossimo avvio il programma li utilizzerà automaticamente.

---

## Controllo durante l'attesa

Premi `CTRL+C` in qualsiasi momento per accedere al menu:

```
co[N]tinua  [P]arti  [C]onfigura  [E]sci
```

- `N` / Invio — Continua l'attesa corrente
- `P` — Riparte dall'inizio del ciclo di lavoro
- `C` — Riconfigura (va diretto all'inserimento dei parametri)
- `E` — Esci dal programma

---

## Requisiti

- Python 3.11+
- `pip install -r requirements.txt`

---

## Autore

**danceoften software** — https://github.com/danceoften
