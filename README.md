<p align="center">
  <img src="timebeeper.svg" alt="TimeBeeper" width="640" />
</p>

# TimeBeeper

Timer for managing work intervals and breaks with sound signals and a progress bar.

---

## Quick Start

**Windows:**
```bash
startbeeper.bat
```
or manually:
```bash
pip install -r requirements.txt
python timebeeper.py
```

**Linux / macOS:**
```bash
chmod +x startbeeper.sh
./startbeeper.sh
```

---

## Initial Setup

On first launch the program enters configuration mode and asks:

| Parameter | Default |
|---|---|
| Username | — |
| Work start time | 08:30 |
| Work end time | 16:30 |
| Work interval (minutes) | 40 |
| Break duration (minutes) | 15 |

Values are saved in `config.json` and reloaded on subsequent launches.

On subsequent launches the program shows `Good morning [Name]!` and asks:

```
[S]tart or [C]onfigure?
```

- Press Enter to start immediately with saved values.
- Type `C` to go directly to configuration.

The username is automatically capitalized (e.g. `mario` → `Mario`).

Times can be entered in `HH:MM`, `HH.MM` or `HH` format (e.g. `8`, `8.30`, `08:30`).

After each input a preview sound confirms the choice.

---

## How It Works

- The program automatically alternates **work** and **break** cycles throughout the working day.
- A **progress bar** shows the current cycle progress:
  - 🔵 **Blue** during work
  - 🟢 **Green** during break
- The bar shows percentage and elapsed time in `HH:MM:SS / HH:MM:SS` format.
- A distinct sound signals the start of each work cycle and each break.
- At the end of the working hours, the program automatically waits for the next day.

---

## Custom Sounds

On first launch the program automatically generates default sounds (`startwork.wav` and `startpause.wav`) in the program folder.

You can replace them with your own:

1. Download short `.wav` files from [Freesound.org](https://freesound.org) (filter by **CC0** license) or use your own.
2. Rename and copy them to the program folder:
   - `startwork.wav` — played at the start of each work cycle
   - `startpause.wav` — played at the start of each break
3. On next launch the program will use them automatically.

---

## Controls

Press `CTRL+C` at any time to access the menu:

```
co[N]tinue  [S]tart  [C]onfigure  [E]xit
```

- `N` / Enter — Continue current wait
- `S` — Restart from the beginning of the work cycle
- `C` — Reconfigure (goes directly to parameter input)
- `E` — Exit the program

---

## Requirements

- Python 3.9+
- `pip install -r requirements.txt`

---

## Author

**danceoften software** — https://github.com/danceoften

---
---

# TimeBeeper

Timer per la gestione di intervalli di lavoro e pause con segnali sonori e progress bar.

---

## Avvio

**Windows:**
```bash
startbeeper.bat
```
oppure manualmente:
```bash
pip install -r requirements.txt
python timebeeper.py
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

- Python 3.9+
- `pip install -r requirements.txt`

---

## Autore

**danceoften software** — https://github.com/danceoften
