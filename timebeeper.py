import json
import math
import time
import wave
import sys
import shutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal

from playsound3 import playsound

# --- Costanti ANSI ---
_AZZURRO = "\033[96m"
_VERDE   = "\033[92m"
_RESET   = "\033[0m"

Modalita = Literal["lavoro", "pausa"]
Azione   = Literal["ok", "parti", "configura", "esci"]

CONFIG_PATH  = Path(__file__).parent / "config.json"
SOUND_LAVORO = Path(__file__).parent / "startwork.wav"
SOUND_PAUSA  = Path(__file__).parent / "startpause.wav"
CONFIG_DEFAULT: dict = {
    "nome": "",
    "ora_inizio": "08:30",
    "ora_fine": "16:30",
    "intervallo_lavoro": 40,
    "durata_pausa": 15,
}


def _genera_wav(path: Path, sequenza: list[tuple[int, int]], pausa_ms: int) -> None:
    """Genera un file WAV sintetizzando una sequenza di (frequenza_hz, durata_ms)."""
    sample_rate = 44100
    buf = bytearray()
    silence = bytes(int(sample_rate * pausa_ms / 1000) * 2)
    for freq, ms in sequenza:
        for i in range(int(sample_rate * ms / 1000)):
            val = int(32767 * math.sin(2 * math.pi * freq * i / sample_rate))
            buf += val.to_bytes(2, "little", signed=True)
        buf += silence
    with wave.open(str(path), "w") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(sample_rate)
        f.writeframes(bytes(buf))


def genera_suoni() -> None:
    """Genera i file WAV di default se non esistono."""
    if not SOUND_LAVORO.exists():
        _genera_wav(SOUND_LAVORO, [(1500, 500), (800, 400)] * 3, 300)
    if not SOUND_PAUSA.exists():
        _genera_wav(SOUND_PAUSA, [(1000, 500), (500, 400)] * 3, 200)


def carica_config() -> dict:
    if CONFIG_PATH.exists():
        with CONFIG_PATH.open(encoding="utf-8") as f:
            return {**CONFIG_DEFAULT, **json.load(f)}
    return CONFIG_DEFAULT.copy()


def salva_config(cfg: dict) -> None:
    with CONFIG_PATH.open("w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


def _fmt_hms(secondi: float) -> str:
    s = int(secondi)
    return f"{s // 3600:02d}:{(s % 3600) // 60:02d}:{s % 60:02d}"


def suona_inizio_lavoro() -> None:
    playsound(str(SOUND_LAVORO))


def suona_inizio_pausa() -> None:
    playsound(str(SOUND_PAUSA))


def mostra_progress_bar(trascorsi: float, totale: float, modalita: Modalita) -> None:
    """Stampa una progress bar colorata con percentuale e tempo trascorso."""
    colore = _AZZURRO if modalita == "lavoro" else _VERDE
    cols = shutil.get_terminal_size().columns
    info = f" {min(trascorsi, totale) / totale * 100:5.1f}%  {_fmt_hms(min(trascorsi, totale))} / {_fmt_hms(totale)}"
    bar_len = max(10, cols - len(info) - 3)
    filled = int(bar_len * min(trascorsi, totale) / totale)
    bar = "█" * filled + "░" * (bar_len - filled)
    print(f"\r{colore}[{bar}]{info}{_RESET}", end="", flush=True)



def attendi(secondi: float, modalita: Modalita = "lavoro") -> Azione:
    """
    Attende per i secondi specificati mostrando una progress bar colorata.
    Intercetta CTRL+C per mostrare un menu di opzioni.
    Restituisce 'ok' se il tempo scade, altrimenti l'azione scelta dall'utente.
    """
    inizio = datetime.now()
    fine_attesa = inizio + timedelta(seconds=secondi)

    while True:
        adesso = datetime.now()
        trascorsi = (adesso - inizio).total_seconds()
        mostra_progress_bar(trascorsi, secondi, modalita)

        if adesso >= fine_attesa:
            print()
            return "ok"

        try:
            time.sleep(1)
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
                print(f"Riprendo fino alle {fine_attesa.strftime('%H:%M:%S')}...")


def parse_orario(orario_str: str) -> time:
    """
    Parsa l'orario supportando i formati:
    - HH:MM (es. 08:30)
    - HH.MM (es. 08.30)
    - HH    (es. 08 -> 08:00)
    """
    s = orario_str.strip().replace(".", ":")
    if ":" not in s:
        s += ":00"
    return datetime.strptime(s, "%H:%M").time()


def pomodoro(
    ora_inizio_lavoro: str = "08:30",
    ora_fine_lavoro: str = "16:30",
    intervallo_lavoro: int = 40,
    durata_pausa: int = 15,
) -> Azione:
    """Avvia il timer di lavoro con pause, rispettando gli orari di inizio e fine giornata."""
    t_inizio = parse_orario(ora_inizio_lavoro)
    t_fine = parse_orario(ora_fine_lavoro)

    print(f"Orario lavorativo: {ora_inizio_lavoro} - {ora_fine_lavoro}")
    print(f"Intervallo di lavoro: {intervallo_lavoro} minuti, pausa: {durata_pausa} minuti")
    print("Premi CTRL+C in qualsiasi momento per il menu opzioni.")

    while True:
        adesso = datetime.now()
        dt_inizio_oggi = datetime.combine(adesso.date(), t_inizio)
        dt_fine_oggi = datetime.combine(adesso.date(), t_fine)

        if adesso >= dt_fine_oggi:
            dt_inizio_domani = dt_inizio_oggi + timedelta(days=1)
            print(f"Giornata terminata! Pausa fino alle {dt_inizio_domani.strftime('%H:%M')} di domani.")
            azione = attendi((dt_inizio_domani - adesso).total_seconds())
            if azione != "ok":
                return azione
            continue

        if adesso < dt_inizio_oggi:
            print(f"In attesa dell'inizio lavoro alle {dt_inizio_oggi.strftime('%H:%M')}.")
            azione = attendi((dt_inizio_oggi - adesso).total_seconds())
            if azione != "ok":
                return azione
            continue

        suona_inizio_lavoro()
        ora_fine_intervallo = adesso + timedelta(minutes=intervallo_lavoro)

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

        suona_inizio_pausa()
        adesso_pausa = datetime.now()
        ora_fine_pausa = adesso_pausa + timedelta(minutes=durata_pausa)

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


def chiedi_configurazione(cfg: dict) -> dict:
    """Chiede i parametri all'utente, mostra i valori attuali come default, salva e restituisce il config aggiornato."""
    nome = input(f"\nCome ti chiami? [{cfg['nome'] or 'non impostato'}]: ").strip()
    if nome:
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
    suona_inizio_lavoro()

    pausa_input = input(f"Durata pausa in minuti (default {cfg['durata_pausa']}): ").strip()
    if pausa_input:
        cfg["durata_pausa"] = int(pausa_input)
    print(f"Durata pausa impostata a {cfg['durata_pausa']} minuti.")
    suona_inizio_pausa()

    salva_config(cfg)
    return cfg


if __name__ == "__main__":
    genera_suoni()
    cfg = carica_config()

    if not cfg.get("nome"):
        cfg = chiedi_configurazione(cfg)
    else:
        print(f"\nBuongiorno {cfg['nome']}!")
        scelta = input("[P]arti o [C]onfigura? ").strip().lower()
        if scelta == "c":
            cfg = chiedi_configurazione(cfg)

    while True:
        azione = pomodoro(cfg["ora_inizio"], cfg["ora_fine"], cfg["intervallo_lavoro"], cfg["durata_pausa"])
        if azione == "configura":
            cfg = chiedi_configurazione(cfg)
        elif azione == "parti":
            pass  # rilancia pomodoro con stessa config
        else:
            break
