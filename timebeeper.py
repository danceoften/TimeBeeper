# =============================================================================
# TimeBeeper — Timer per intervalli di lavoro e pause
# =============================================================================
# Questo programma alterna automaticamente cicli di lavoro e pausa durante
# la giornata lavorativa, segnalando ogni cambio con un suono e mostrando
# una progress bar colorata nel terminale.
#
# Concetti Python dimostrati in questo file:
#   - Lettura/scrittura di file JSON (configurazione persistente)
#   - Generazione di audio WAV con la libreria standard (wave + math)
#   - Gestione del tempo con datetime e timedelta
#   - Escape codes ANSI per colorare l'output nel terminale
#   - Intercettazione di CTRL+C con KeyboardInterrupt
#   - Type hints con Literal per valori enumerati
#   - Pathlib per gestire i percorsi dei file in modo cross-platform
# =============================================================================

import json          # lettura e scrittura di file JSON
import math          # funzione seno per generare le onde audio
import time          # time.sleep() per attendere un secondo alla volta
import wave          # scrittura di file audio WAV
import sys           # sys.exit() per uscire dal programma
import shutil        # shutil.get_terminal_size() per la larghezza del terminale
from datetime import datetime, timedelta  # gestione di date e durate
from pathlib import Path                  # percorsi file cross-platform
from typing import Literal                # type hint per valori fissi

from playsound3 import playsound          # riproduzione audio cross-platform

# =============================================================================
# Costanti ANSI per colorare il testo nel terminale
# \033[ è la sequenza di escape, il numero indica il colore, m chiude
# =============================================================================
_AZZURRO = "\033[96m"   # usato durante il lavoro
_VERDE   = "\033[92m"   # usato durante la pausa
_RESET   = "\033[0m"    # ripristina il colore di default

# Type alias: limitano i valori accettati a quelli elencati (come un enum leggero)
Modalita = Literal["lavoro", "pausa"]
Azione   = Literal["ok", "parti", "configura", "esci"]

# =============================================================================
# Percorsi dei file — Path(__file__).parent è la cartella dove si trova
# questo script, così i file vengono trovati indipendentemente da dove
# si lancia il programma
# =============================================================================
CONFIG_PATH  = Path(__file__).parent / "config.json"
SOUND_LAVORO = Path(__file__).parent / "startwork.wav"
SOUND_PAUSA  = Path(__file__).parent / "startpause.wav"

# Valori di default usati al primo avvio o se mancano chiavi nel config
CONFIG_DEFAULT: dict = {
    "nome": "",
    "ora_inizio": "08:30",
    "ora_fine": "16:30",
    "intervallo_lavoro": 40,
    "durata_pausa": 15,
}


# =============================================================================
# GENERAZIONE AUDIO
# =============================================================================

def _genera_wav(path: Path, sequenza: list[tuple[int, int]], pausa_ms: int) -> None:
    """
    Genera un file WAV sintetizzando una sequenza di toni.

    Come funziona la sintesi audio:
    - Un suono è una variazione di pressione dell'aria nel tempo
    - Digitalmente lo rappresentiamo come una serie di numeri (campioni)
    - Ogni campione è il valore dell'onda in un istante
    - Con 44100 campioni al secondo (CD quality) otteniamo audio fedele
    - math.sin() genera un'onda sinusoidale pura alla frequenza desiderata

    Args:
        path:      dove salvare il file WAV
        sequenza:  lista di (frequenza_hz, durata_ms) da suonare in sequenza
        pausa_ms:  millisecondi di silenzio tra un tono e l'altro
    """
    sample_rate = 44100  # campioni per secondo (standard CD)
    buf = bytearray()    # buffer dove accumuliamo i campioni audio

    # Silenzio tra i toni: bytes di zeri per pausa_ms millisecondi
    # *2 perché ogni campione occupa 2 byte (16 bit)
    silence = bytes(int(sample_rate * pausa_ms / 1000) * 2)

    for freq, ms in sequenza:
        # Numero di campioni per questa nota
        n_campioni = int(sample_rate * ms / 1000)
        for i in range(n_campioni):
            # Formula dell'onda sinusoidale: A * sin(2π * f * t)
            # i / sample_rate = tempo in secondi del campione i-esimo
            val = int(32767 * math.sin(2 * math.pi * freq * i / sample_rate))
            # Convertiamo il valore in 2 byte little-endian con segno
            buf += val.to_bytes(2, "little", signed=True)
        buf += silence  # pausa dopo ogni tono

    # Scriviamo il buffer nel file WAV con i metadati corretti
    with wave.open(str(path), "w") as f:
        f.setnchannels(1)        # mono (1 canale)
        f.setsampwidth(2)        # 2 byte per campione (16 bit)
        f.setframerate(sample_rate)
        f.writeframes(bytes(buf))


def genera_suoni() -> None:
    """
    Genera i file WAV di default al primo avvio, solo se non esistono già.
    L'utente può sostituirli con file propri senza modificare il codice.
    """
    if not SOUND_LAVORO.exists():
        # Tono alto-basso ripetuto 3 volte: suono energico per il lavoro
        _genera_wav(SOUND_LAVORO, [(1500, 500), (800, 400)] * 3, 300)
    if not SOUND_PAUSA.exists():
        # Tono medio-basso ripetuto 3 volte: suono più rilassato per la pausa
        _genera_wav(SOUND_PAUSA, [(1000, 500), (500, 400)] * 3, 200)


# =============================================================================
# CONFIGURAZIONE
# =============================================================================

def carica_config() -> dict:
    """
    Legge config.json se esiste e lo unisce ai valori di default.
    L'operatore ** (unpacking) su dizionari permette di fare il merge:
    {**default, **salvato} → i valori salvati sovrascrivono i default.
    """
    if CONFIG_PATH.exists():
        with CONFIG_PATH.open(encoding="utf-8") as f:
            return {**CONFIG_DEFAULT, **json.load(f)}
    # Prima volta: restituisce una copia dei default (non il riferimento originale)
    return CONFIG_DEFAULT.copy()


def salva_config(cfg: dict) -> None:
    """Scrive il dizionario di configurazione su config.json."""
    with CONFIG_PATH.open("w", encoding="utf-8") as f:
        # indent=2 rende il JSON leggibile, ensure_ascii=False preserva gli accenti
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def chiedi_configurazione(cfg: dict) -> dict:
    """
    Chiede i parametri all'utente in modo interattivo.
    Se l'utente preme Invio senza digitare nulla, mantiene il valore attuale.
    Al termine salva tutto in config.json e riproduce i suoni di anteprima.
    """
    nome = input(f"\nCome ti chiami? [{cfg['nome'] or 'non impostato'}]: ").strip()
    if nome:
        # capitalize() mette maiuscola solo la prima lettera (es. mario → Mario)
        cfg["nome"] = nome.capitalize()

    ora_inizio = input(f"Ora inizio lavoro (default {cfg['ora_inizio']}): ").strip()
    if ora_inizio:
        cfg["ora_inizio"] = ora_inizio

    ora_fine = input(f"Ora fine lavoro (default {cfg['ora_fine']}): ").strip()
    if ora_fine:
        cfg["ora_fine"] = ora_fine

    intervallo_input = input(f"Intervallo di lavoro in minuti (default {cfg['intervallo_lavoro']}): ").strip()
    if intervallo_input:
        cfg["intervallo_lavoro"] = int(intervallo_input)
    print(f"Intervallo di lavoro impostato a {cfg['intervallo_lavoro']} minuti.")
    suona_inizio_lavoro()  # anteprima del suono di lavoro

    pausa_input = input(f"Durata pausa in minuti (default {cfg['durata_pausa']}): ").strip()
    if pausa_input:
        cfg["durata_pausa"] = int(pausa_input)
    print(f"Durata pausa impostata a {cfg['durata_pausa']} minuti.")
    suona_inizio_pausa()   # anteprima del suono di pausa

    salva_config(cfg)
    return cfg


# =============================================================================
# AUDIO PLAYBACK
# =============================================================================

def suona_inizio_lavoro() -> None:
    playsound(str(SOUND_LAVORO))


def suona_inizio_pausa() -> None:
    playsound(str(SOUND_PAUSA))


# =============================================================================
# PROGRESS BAR
# =============================================================================

def _fmt_hms(secondi: float) -> str:
    """
    Converte secondi in stringa HH:MM:SS.
    Usa la divisione intera (//) e il modulo (%) per estrarre ore, minuti, secondi.
    Esempio: 3661 secondi → "01:01:01"
    """
    s = int(secondi)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def mostra_progress_bar(trascorsi: float, totale: float, modalita: Modalita) -> None:
    """
    Stampa una progress bar colorata che si aggiorna sulla stessa riga.

    Tecnica usata: il carattere \\r (carriage return) riporta il cursore
    all'inizio della riga senza andare a capo, permettendo di sovrascrivere
    il testo precedente. end="" evita il newline automatico di print().
    flush=True forza la scrittura immediata nel terminale.
    """
    colore = _AZZURRO if modalita == "lavoro" else _VERDE

    # Larghezza attuale del terminale (si adatta se l'utente ridimensiona)
    cols = shutil.get_terminal_size().columns

    # Parte testuale a destra della barra: percentuale e tempo
    # min() evita di superare il 100% per imprecisioni di timing
    info = f" {min(trascorsi, totale) / totale * 100:5.1f}%  {_fmt_hms(min(trascorsi, totale))} / {_fmt_hms(totale)}"

    # Spazio disponibile per la barra (sottraiamo le parentesi [ ] e l'info)
    bar_len = max(10, cols - len(info) - 3)

    # Numero di blocchi pieni proporzionale al progresso
    filled = int(bar_len * min(trascorsi, totale) / totale)
    bar = "█" * filled + "░" * (bar_len - filled)

    print(f"\r{colore}[{bar}]{info}{_RESET}", end="", flush=True)


# =============================================================================
# ATTESA CON MENU INTERATTIVO
# =============================================================================

def attendi(secondi: float, modalita: Modalita = "lavoro") -> Azione:
    """
    Attende per i secondi specificati aggiornando la progress bar ogni secondo.

    Gestione di CTRL+C:
    Quando l'utente preme CTRL+C, Python solleva l'eccezione KeyboardInterrupt.
    Il blocco try/except la intercetta e mostra un menu invece di terminare.
    Questo è un pattern comune per creare programmi interattivi robusti.

    Returns:
        "ok"        — il tempo è scaduto normalmente
        "parti"     — l'utente vuole ripartire dall'inizio
        "configura" — l'utente vuole riconfigurare
        "esci"      — l'utente vuole uscire (gestito con sys.exit)
    """
    inizio = datetime.now()
    fine_attesa = inizio + timedelta(seconds=secondi)

    while True:
        adesso = datetime.now()
        trascorsi = (adesso - inizio).total_seconds()
        mostra_progress_bar(trascorsi, secondi, modalita)

        if adesso >= fine_attesa:
            print()       # va a capo dopo la progress bar
            return "ok"

        try:
            time.sleep(1)  # aspetta 1 secondo, poi aggiorna la barra
        except KeyboardInterrupt:
            print("\n")
            scelta = input("co[N]tinua  [P]arti  [C]onfigura  [E]sci: ").strip().lower()
            if scelta == "p":
                return "parti"
            elif scelta == "c":
                return "configura"
            elif scelta == "e":
                print("\nUscita dal programma.")
                sys.exit(0)
            else:
                # Qualsiasi altro tasto (incluso Invio) riprende l'attesa
                print(f"Riprendo fino alle {fine_attesa.strftime('%H:%M:%S')}...")


# =============================================================================
# PARSING ORARI
# =============================================================================

def parse_orario(orario_str: str) -> time:
    """
    Converte una stringa orario in oggetto time, accettando più formati:
    - "8"     → 08:00
    - "8.30"  → 08:30
    - "08:30" → 08:30

    strptime() analizza la stringa secondo il formato indicato (%H=ore, %M=minuti).
    .time() estrae solo la parte oraria dal datetime restituito.
    """
    s = orario_str.strip().replace(".", ":")  # normalizza il separatore
    if ":" not in s:
        s += ":00"                             # aggiunge i minuti se assenti
    return datetime.strptime(s, "%H:%M").time()


# =============================================================================
# CICLO PRINCIPALE LAVORO/PAUSA
# =============================================================================

def pomodoro(
    ora_inizio_lavoro: str = "08:30",
    ora_fine_lavoro: str = "16:30",
    intervallo_lavoro: int = 40,
    durata_pausa: int = 15,
) -> Azione:
    """
    Gestisce il ciclo continuo lavoro→pausa→lavoro per tutta la giornata.

    Logica:
    1. Se siamo dopo l'orario di fine → attendi fino a domani mattina
    2. Se siamo prima dell'orario di inizio → attendi l'inizio
    3. Altrimenti → avvia un intervallo di lavoro seguito da una pausa
    4. Ripeti finché non finisce la giornata o l'utente interrompe

    datetime.combine() unisce la data di oggi con un orario (time object)
    per ottenere un datetime completo su cui fare calcoli di durata.
    """
    t_inizio = parse_orario(ora_inizio_lavoro)
    t_fine   = parse_orario(ora_fine_lavoro)

    print(f"Orario lavorativo: {ora_inizio_lavoro} - {ora_fine_lavoro}")
    print(f"Intervallo di lavoro: {intervallo_lavoro} minuti, pausa: {durata_pausa} minuti")
    print("Premi CTRL+C in qualsiasi momento per il menu opzioni.")

    while True:
        adesso        = datetime.now()
        dt_inizio_oggi = datetime.combine(adesso.date(), t_inizio)
        dt_fine_oggi   = datetime.combine(adesso.date(), t_fine)

        # --- Caso 1: giornata terminata ---
        if adesso >= dt_fine_oggi:
            dt_inizio_domani = dt_inizio_oggi + timedelta(days=1)
            print(f"Giornata terminata! Pausa fino alle {dt_inizio_domani.strftime('%H:%M')} di domani.")
            azione = attendi((dt_inizio_domani - adesso).total_seconds())
            if azione != "ok":
                return azione
            continue

        # --- Caso 2: troppo presto, lavoro non ancora iniziato ---
        if adesso < dt_inizio_oggi:
            print(f"In attesa dell'inizio lavoro alle {dt_inizio_oggi.strftime('%H:%M')}.")
            azione = attendi((dt_inizio_oggi - adesso).total_seconds())
            if azione != "ok":
                return azione
            continue

        # --- Caso 3: siamo nell'orario lavorativo → avvia intervallo ---
        suona_inizio_lavoro()
        ora_fine_intervallo = adesso + timedelta(minutes=intervallo_lavoro)

        # Se l'intervallo sforerebbe la fine giornata, tronca all'orario di fine
        if ora_fine_intervallo > dt_fine_oggi:
            print(f"Lavora fino alla fine della giornata ({dt_fine_oggi.strftime('%H:%M')}).")
            azione = attendi((dt_fine_oggi - adesso).total_seconds(), "lavoro")
            if azione != "ok":
                return azione
            continue

        print(f"Lavora per {intervallo_lavoro} minuti fino alle {ora_fine_intervallo.strftime('%H:%M')}.")
        azione = attendi(intervallo_lavoro * 60, "lavoro")
        if azione != "ok":
            return azione

        # --- Pausa ---
        suona_inizio_pausa()
        adesso_pausa  = datetime.now()
        ora_fine_pausa = adesso_pausa + timedelta(minutes=durata_pausa)

        # Se la pausa sforerebbe la fine giornata, tronca
        if ora_fine_pausa > dt_fine_oggi:
            print(f"Pausa fino alla fine della giornata ({dt_fine_oggi.strftime('%H:%M')}).")
            azione = attendi((dt_fine_oggi - adesso_pausa).total_seconds(), "pausa")
            if azione != "ok":
                return azione
            continue

        print(f"Inizia la pausa di {durata_pausa} minuti fino alle {ora_fine_pausa.strftime('%H:%M')}.")
        azione = attendi(durata_pausa * 60, "pausa")
        if azione != "ok":
            return azione

        print("Pausa terminata! Riprendi il lavoro.")


# =============================================================================
# ENTRY POINT
# =============================================================================
# Questo blocco viene eseguito solo quando si lancia direttamente il file
# (non quando viene importato come modulo da un altro script).

if __name__ == "__main__":
    genera_suoni()       # crea i WAV se non esistono
    cfg = carica_config()

    # Icona Unicode + titolo all'avvio
    print("\n⏱  TimeBeeper")
    print("-" * 14)

    # Primo avvio: nessun nome configurato → vai diretto alla configurazione
    if not cfg.get("nome"):
        cfg = chiedi_configurazione(cfg)
    else:
        print(f"\nBuongiorno {cfg['nome']}!")
        scelta = input("[P]arti o [C]onfigura? ").strip().lower()
        if scelta == "c":
            cfg = chiedi_configurazione(cfg)

    # Loop principale: gestisce le azioni restituite dal timer
    while True:
        azione = pomodoro(cfg["ora_inizio"], cfg["ora_fine"], cfg["intervallo_lavoro"], cfg["durata_pausa"])
        if azione == "configura":
            cfg = chiedi_configurazione(cfg)   # riconfigura e rilancia
        elif azione == "parti":
            pass                               # rilancia pomodoro con la stessa config
        else:
            break                              # "esci" o fine normale
