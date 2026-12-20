# -*- coding: utf-8 -*-
"""ELETTROFONI — che cosa esce oggi: il post o il reel.

Decisioni del proprietario, 15/11/2026:
  «Uno strumento al giorno è troppo» → le schede nuove escono lunedì,
  mercoledì e venerdì alle 18;
  «Facciamo che nei giorni in cui non esce il post esce il reel» → martedì,
  giovedì e sabato alle 18 esce il reel della scheda uscita il giorno
  prima, la domenica alle 18 il reel HeyGen sulla scheda andata meglio
  (uno a settimana, non più due). I rifacimenti delle 12:30 si fermano.
Un'uscita al giorno, sempre alle 18: chi ci segue sa quando guardare.

PIÙ il reel di mezzogiorno, tutti i giorni (20/11/2026, il proprietario:
«stiamo crescendo meno. rimedia»). ERRORE MIO, da non rifare: il 15/11 alla
domanda «i reel delle 12:30?» aveva risposto «Restano», e io dopo ho letto
«un'uscita al giorno» come se li cancellasse. Prima del 15/11 uscivano 2
reel al giorno e arrivavano ~11 follower al giorno; dal 16 al 20/11 è uscito
1 reel in 5 giorni e ne è arrivato ~1 al giorno. Il 98% di chi ci vede non
ci segue, e arriva dai reel. Regola: quando una risposta nuova sembra
contraddirne una vecchia, si chiede, non si sceglie da soli quale vale.

Gli inneschi restano quotidiani (cron-job.org alle 18 chiama
pubblica.yml, più i cron di GitHub): è questo file che dice a pubblica.yml
se oggi tocca al post o al reel, e a reel.yml quale reel. Un solo posto
per la regola, così pubblica.py, sentinella.py e pubblica_reel.py non
possono andare in disaccordo (prima della sentinella c'era una copia a
mano dei giorni, controllata da una prova: ora non serve).

Qui niente import pesanti: la sentinella gira con il solo `requests`.

    python calendario.py        # stampa «post» o «reel» per oggi
"""
import datetime as dt
import json
import pathlib
import zoneinfo

ROMA = zoneinfo.ZoneInfo("Europe/Rome")
RADICE = pathlib.Path(__file__).resolve().parent

GIORNI_USCITA = (0, 2, 4)   # lunedì, mercoledì, venerdì (0 = lunedì)
GIORNO_HEYGEN = 6           # domenica


def data_italiana(iso):
    return dt.datetime.fromisoformat(iso).astimezone(ROMA).date()


def ultimo_giorno_uscita(giorno, giorni=GIORNI_USCITA):
    """Il giorno d'uscita più recente, `giorno` compreso."""
    while giorno.weekday() not in giorni:
        giorno -= dt.timedelta(days=1)
    return giorno


def oggi_si_pubblica(pubblicati, oggi):
    """Vero nei giorni d'uscita, e nei giorni da reel SOLO per recuperare
    un giorno d'uscita rimasto senza post (un lunedì saltato esce martedì,
    non mercoledì insieme alla scheda del mercoledì). Quel giorno il reel
    slitta: un'uscita al giorno."""
    if oggi.weekday() in GIORNI_USCITA:
        return True
    previsto = ultimo_giorno_uscita(oggi)
    return not any(data_italiana(x["quando"]) >= previsto for x in pubblicati)


# Il reel di MEZZOGIORNO (12:30, un rifacimento) e l'uscita delle 18 sono
# due passate distinte: una cosa uscita prima di questa ora appartiene al
# mezzogiorno, il resto alla sera. Serve perché «un reel al giorno» vale per
# ciascuna passata, non per la giornata (20/11/2026, vedi REEL_MEZZOGIORNO).
ORA_SERA = 16

# Reel di mezzogiorno SOSPESO per una settimana (proprietario, 20/12/2026:
# «Ferma mezzogiorno»). Dal 09 al 18/12 i reel raggiungevano 150-250
# account, rifacimenti e schede nuove allo stesso modo (Synthi AKS alle 18:
# 229), e i follower erano fermi a 634-635. L'ipotesi: due reel al giorno
# quasi uguali, che Instagram distribuisce sempre meno. La prova è una
# settimana col solo reel delle 18; il 27/12 il mezzogiorno riparte da solo
# e si confrontano le coperture delle 18 di questa settimana con quelle
# dal 10 al 19/12. Per prolungare o accorciare si cambia solo questa riga.
MEZZOGIORNO_SOSPESO = (dt.date(2026, 12, 20), dt.date(2026, 12, 26))


def mezzogiorno_sospeso(oggi):
    return MEZZOGIORNO_SOSPESO[0] <= oggi <= MEZZOGIORNO_SOSPESO[1]


def fascia(iso):
    ora = dt.datetime.fromisoformat(iso).astimezone(ROMA).hour
    return "sera" if ora >= ORA_SERA else "mezzogiorno"


def reel_di_oggi(stato, oggi, solo_fascia=None):
    """Gli slug dei reel già usciti oggi (fuso di Roma); con `solo_fascia`
    («mezzogiorno» o «sera») solo quelli di quella passata."""
    return [r["slug"] for r in stato.get("reel", [])
            if r.get("quando") and data_italiana(r["quando"]) == oggi
            and (solo_fascia is None or fascia(r["quando"]) == solo_fascia)]


def cosa_oggi(stato, oggi=None):
    oggi = oggi or dt.datetime.now(ROMA).date()
    return "post" if oggi_si_pubblica(stato.get("pubblicati", []), oggi) else "reel"


def leggi_stato():
    f = RADICE / "stato.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {"pubblicati": []}


if __name__ == "__main__":
    print(cosa_oggi(leggi_stato()))
