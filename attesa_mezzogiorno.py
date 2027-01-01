"""Quanti secondi aspettare prima di lanciare il reel di mezzogiorno, o «no».

Il 01/01/2027 il reel non è uscito: i cron di GitHub delle 12:35-15:05 sono
arrivati tutti la sera (ritardo misurato a dicembre: da 3 a 10 ore). Perciò
mezzogiorno.yml ha cron di notte, e chi arriva in mattinata aspetta le 12:30
di Roma (quindi l'ora legale non lo tocca).
"""
import datetime as dt
import zoneinfo

ROMA = zoneinfo.ZoneInfo("Europe/Rome")
ATTESA_MAX = 4 * 3600          # chi arriva prima delle 8:30 lascia ai prossimi
ULTIMA = dt.time(15, 0)        # dopo sarebbe troppo vicino all'uscita delle 18


def attesa(ora):
    ora = ora.astimezone(ROMA)
    if ora.time() > ULTIMA:
        return None
    meta = ora.replace(hour=12, minute=30, second=0, microsecond=0)
    s = int((meta - ora).total_seconds())
    return None if s > ATTESA_MAX else max(s, 0)


if __name__ == "__main__":
    a = attesa(dt.datetime.now(ROMA))
    print("no" if a is None else a)
