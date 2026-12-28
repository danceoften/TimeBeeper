# To-Do List - TimeBeeper

## Prossimi sviluppi

### 1. Configurazione e Persistenza
- [x] **File di configurazione JSON**: Implementare la lettura/scrittura di un file `config.json` nella root del programma.
- [x] **Salvataggio preferenze**: Memorizzare orari (inizio/fine), intervalli e nome utente per non doverli reinserire ad ogni avvio.
- [x] **Avvio rapido**: Se il nome è già configurato, mostra `[P]arti o [C]onfigura?` e parte con Invio.

### 2. Audio Avanzato
- [x] **Suoni WAV generati proceduralmente**: al primo avvio genera `startwork.wav` e `startpause.wav` con `wave`+`math` (built-in). I file replicano i beep originali e sono esclusi dal repo (`.gitignore`).
- [x] **Supporto cross-platform**: `playsound3` (wheel precompilata, zero compilatori) per Windows, macOS e Linux.

### 3. User Experience (UX)
- [x] **Prompt Personalizzato**: Aggiungere il nome utente nella configurazione.
- [x] **Benvenuto**: Visualizzare messaggio "Buongiorno [Nome]!" all'avvio se il nome è presente.
- [x] **Capitalizzazione nome**: Il nome utente viene capitalizzato automaticamente (es. `mario` → `Mario`).
- [x] **Menu CTRL+C migliorato**: `co[N]tinua  [P]arti  [C]onfigura  [E]sci` — [C]onfigura va diretto alla config senza prompt intermedio.

### 4. Integrazione Sistema Operativo
- [ ] **Avvio Automatico**: Creare un meccanismo (es. file `.bat` in Esecuzione Automatica o script di registro) per lanciare il programma all'avvio di Windows.
- [ ] **Esecuzione Background**: Valutare l'esecuzione ridotta a icona o in background.