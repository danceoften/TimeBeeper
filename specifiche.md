# Specifiche per il programma timer di lavoro con pause
**Data**: 28 gennaio 2026
**Versione**: 0.9-beta

---

## **Descrizione generale**
Il programma è un timer per gestire intervalli di lavoro e pause, con suoni distinti per segnalare l'inizio del lavoro e l'inizio della pausa. Salva la configurazione in un file `config.json` locale per non richiedere reinserimento ad ogni avvio.

---

## **Requisiti funzionali**

### **1. Input utente e configurazione**
- Al primo avvio (o se `config.json` è assente o il nome non è impostato) il programma entra automaticamente in modalità configurazione.
- Agli avvii successivi mostra `Buongiorno [Nome]!` e chiede `[P]arti o [C]onfigura?`.
- Premendo Invio (default `P`) parte direttamente con i valori salvati.
- Scegliendo `C` entra direttamente nel loop di configurazione che chiede:
  - **Nome utente** — salvato in `config.json`, usato nel messaggio di benvenuto. La prima lettera viene capitalizzata automaticamente.
  - **Ora inizio lavoro** — default `08:30`.
  - **Ora fine lavoro** — default `16:30`.
  - **Intervallo di lavoro** — default `40 minuti`.
  - **Durata pausa** — default `15 minuti`.
- I valori attuali del config sono mostrati come default ad ogni campo.
- Al termine della configurazione i valori sono salvati in `config.json`.

---

### **2. Suoni**
- **Suono inizio lavoro**: Un **suono intermittente e ripetuto (tipo squillo di telefono)** per essere chiaramente udibile. Deve essere riprodotto:
    - **Immediatamente dopo che l'utente inserisce la durata del lavoro e preme `Invio`** (preview).
    - All'inizio di ogni intervallo di lavoro.
- **Suono inizio pausa**: Un **tono bitonale discendente (alto-basso)**, più lento e ritmico, per segnalare un cambio di stato. Deve essere riprodotto:
    - **Immediatamente dopo che l'utente inserisce la durata della pausa e preme `Invio`** (preview).
    - All'inizio di ogni pausa.

#### **Note sui suoni**
- I suoni sono file WAV generati proceduralmente al primo avvio con `wave` e `math` (built-in).
- Riprodotti con `playsound3` (cross-platform: Windows, macOS, Linux).
- **Suono inizio lavoro**: sequenza 1500Hz/800Hz ripetuta 3 volte.
- **Suono inizio pausa**: sequenza 1000Hz/500Hz ripetuta 3 volte.

---

### **3. Messaggi di output**
- Durante il lavoro: `Lavora per [durata] minuti fino alle [ora fine lavoro].`
- Durante la pausa: `Inizia la pausa di [durata] minuti fino alle [ora fine pausa].`

---

### **4. Calcolo automatico delle ore**
- Il programma deve calcolare automaticamente l'ora di fine per ogni intervallo di lavoro e pausa, e visualizzarla nei messaggi.

---

### **5. Progress Bar**
- Durante ogni attesa (lavoro o pausa) viene mostrata una progress bar a caratteri che si aggiorna ogni secondo.
- La barra è colorata tramite ANSI escape codes:
  - **Azzurro** (`\033[96m`) durante il lavoro.
  - **Verde** (`\033[92m`) durante la pausa.
- Formato: `[████████░░░░]  75.0%  00:30:00 / 00:40:00`
- La larghezza della barra si adatta automaticamente alla larghezza del terminale (`shutil.get_terminal_size()`).
- La barra sovrascrive la riga corrente con `\r` senza scorrere il terminale.
- I colori ANSI funzionano su Windows Terminal e PowerShell moderno.

---

### **6. Gestione Interruzioni e Riconfigurazione**
- L'utente può interrompere il timer in qualsiasi momento con `CTRL+C`.
- **Menu**:
  ```
  co[N]tinua  [P]arti  [C]onfigura  [E]sci
  ```
  - **[N] / Invio**: Riprende l'attesa corrente.
  - **[P]arti**: Riparte dall'inizio del ciclo di lavoro con la configurazione attuale.
  - **[C]onfigura**: Va direttamente all'inserimento dei parametri senza prompt intermedio.
  - **[E]sci**: Chiude il programma.

### **7. Persistenza configurazione**
- I parametri sono salvati in `config.json` nella cartella del programma.
- Il file è escluso dal versionamento (`.gitignore`); il repository include solo `config.example.json` come template.
- Struttura del file:
```json
{
  "nome": "",
  "ora_inizio": "08:30",
  "ora_fine": "16:30",
  "intervallo_lavoro": 40,
  "durata_pausa": 15
}
```

---

## **Requisiti tecnici**

### **1. Linguaggio e librerie**
- **Linguaggio**: Python 3.11.
- **Librerie**:
  - `json` per la lettura/scrittura del file di configurazione.
  - `pathlib.Path` per la gestione del path del file di configurazione.
  - `time` per gestire i timer.
  - `playsound3` per riprodurre i suoni WAV (cross-platform: Windows, macOS, Linux).
  - `wave` e `math` (built-in) per generare i file WAV al primo avvio.
  - `datetime` per calcolare le ore di fine.
  - `shutil` per rilevare la larghezza del terminale.
  - `sys` per la gestione dell'uscita dal programma.

---

### **2. Struttura del codice**
- **Funzioni**:
  - `suona_inizio_lavoro()`: Riproduce il suono di inizio lavoro.
  - `suona_inizio_pausa()`: Riproduce il suono di inizio pausa.
  - `mostra_progress_bar(trascorsi, totale, modalita)`: Stampa la progress bar colorata con percentuale e tempo.
  - `attendi(secondi, modalita)`: Attende il tempo specificato aggiornando la progress bar ogni secondo.
  - `parse_orario(orario_str)`: Parsa l'orario nei formati `HH:MM`, `HH.MM` o `HH`.
  - `carica_config()`: Legge `config.json` e restituisce il dizionario di configurazione.
  - `salva_config(cfg)`: Scrive il dizionario di configurazione su `config.json`.
  - `chiedi_configurazione(cfg)`: Chiede i parametri all'utente, mostra i default attuali, salva e restituisce il config aggiornato.
  - `pomodoro(ora_inizio, ora_fine, intervallo_lavoro, durata_pausa)`: Gestisce il ciclo di lavoro e pause.

---

### **3. Esempio di flusso**
1. Al primo avvio (o senza nome configurato) il programma entra automaticamente in configurazione e chiede nome e parametri.
2. Agli avvii successivi mostra il benvenuto e chiede `[P]arti o [C]onfigura?`.
3. **Preview dei suoni** durante la configurazione:
   - Dopo l'inserimento dell'intervallo di lavoro, suona il suono di inizio lavoro.
   - Dopo l'inserimento della durata pausa, suona il suono di inizio pausa.
4. Il programma avvia il timer e mostra i messaggi con le ore di fine calcolate.
5. Il programma avvisa che è terminato l'orario di lavoro se è l'ora di fine, e passa alla pausa fino alla successiva ora di inizio lavoro.
6. Durante qualsiasi attesa, l'utente può premere `CTRL+C` per accedere al menu `co[N]tinua  [P]arti  [C]onfigura  [E]sci`.
7. Il programma ripete il processo per ogni intervallo di lavoro e pausa.
---
