# -*- coding: utf-8 -*-
"""ELETTROFONI — pubblica UN reel. Uno solo, a comando.

PERCHÉ È UN FILE A PARTE. Il publisher quotidiano non deve toccare i
reel: il post è la missione e deve restare semplice. I reel si pubblicano
a mano, quando si decide, e uno per volta.

LA REGOLA CHE COMANDA QUI. Il budget di elaborazione video dell'account
si esaurisce dopo una dozzina di container, e lo consumano ANCHE i
tentativi falliti. Quindi: UN tentativo. Se fallisce ci si ferma, si
segnala e si aspetta un'ora prima di riprovare — a mano, dopo aver
capito il perché. Nessun ciclo di retry, per nessun motivo.

Il file lo si costruisce e verifica prima con `genera_reel.py`, che non
pubblica niente. Qui si pubblica e basta.
"""
import datetime as dt
import sys

import contenuti
import pubblica as P
import token_ig


import genera_reel

# I reel usciti prima del 07/10/2026 non hanno il campo «formato»: sono
# tutti del formato 1 (sette scene di testo, 28 secondi).
FORMATO = 2
# Dal 21/10/2026, in prova: il formato 3 è il reel PARLATO (Dinamo con la
# voce sintetica, genera_reel_voce.py, file reel3.mp4). Lo hanno le schede
# con `reel_voce`, a giorni alterni, così le metriche confrontano i due.
FORMATO_VOCE = 3
# Dal 12/11/2026, in prova: il formato 4 è il parlato fatto con HeyGen
# (voce «Dinamo v3» e Dinamo di latta animato, genera_reel_heygen.py). Il
# runner non ha HeyGen: il file lo costruisce la sessione e lo committa in
# docs/tavole/<slug>/reel4.mp4. Se c'è, si pubblica quello.
FORMATO_HEYGEN = 4
NOME_HEYGEN = "reel4.mp4"


def heygen_pronto(scheda):
    return (P.RADICE / "docs" / "tavole" / scheda["slug"] / NOME_HEYGEN).exists()
FINESTRA_REEL = (12, 23)   # ore italiane: il reel esce alle 18 (dal 15/11/2026); dalle 12 per i lanci a mano


def formato_di(scheda):
    if heygen_pronto(scheda):
        return FORMATO_HEYGEN
    return FORMATO_VOCE if contenuti.parlato(scheda) else FORMATO


def file_di(scheda):
    """Il nome del file su Pages: reel3.mp4 per il parlato, reel2.mp4 per
    il formato 2, reel4.mp4 se la sessione ha già fatto quello con HeyGen.
    L'import è qui dentro perché genera_reel_voce tira numpy, che al
    publisher non serve."""
    if heygen_pronto(scheda):
        return NOME_HEYGEN
    if contenuti.parlato(scheda):
        import genera_reel_voce
        return genera_reel_voce.NOME_FILE
    return genera_reel.NOME_FILE


def gia_pubblicati(stato, formato=None):
    """Gli slug che hanno già un reel; con `formato`, solo di quel formato."""
    return {r["slug"] for r in stato.get("reel", [])
            if formato is None or r.get("formato", 1) == formato}


def main(slug):
    import speciali
    scheda = next((s for s in contenuti.SCHEDE if s["slug"] == slug), None)
    # Un contenuto fuori catalogo (speciali.py) non è una scheda: non ha un
    # carosello da cui dipendere, ha la sua didascalia e non tagga nessuno.
    speciale = speciali.trova(slug) if scheda is None else None
    if speciale is not None:
        errori = speciali.valida(speciale)
        if errori:
            print(f"[stop] fuori catalogo '{slug}' non valido: {errori}"); return 1
        scheda = speciale
    if scheda is None:
        print(f"[stop] nessuna scheda '{slug}'"); return 1

    stato = P.leggi_stato()

    # La finestra oraria vale anche qui (21/10/2026): la routine delle
    # 19:30 era rimasta in coda due ore per un blocco della sessione, e un
    # cron di GitHub può arrivare anche di notte. Si scavalca solo
    # dichiarandolo (input `forza`), come per il post.
    # La finestra dei reel parte alle 12, non alle 16: i rifacimenti delle
    # 12:30 li ha approvati il proprietario il 07/10/2026 (accorgimento del
    # 22/10, quando la finestra del post li avrebbe fermati in silenzio).
    import os
    ora = P.dt.datetime.now(P.ROMA).hour
    if os.environ.get("FORZA_ORARIO") != "1" and not FINESTRA_REEL[0] <= ora < FINESTRA_REEL[1]:
        print(f"[stop] fuori dalla finestra dei reel {FINESTRA_REEL[0]}:00-{FINESTRA_REEL[1]}:00 "
              "italiane: il reel resta da fare.")
        return 0

    formato = formato_di(scheda) if speciale is None else FORMATO
    # Idempotenza: come per i post, sta nello stato, non nell'API. Un reel
    # del formato 2 o 3 vale lo stesso: uno per scheda. Il formato 4
    # (HeyGen) invece è un reel IN PIÙ, due volte a settimana, sulle schede
    # andate meglio (proprietario, 12/11/2026; scegli_heygen.py): conta
    # solo se quella scheda ha già il SUO reel HeyGen.
    if formato == FORMATO_HEYGEN:
        if slug in gia_pubblicati(stato, FORMATO_HEYGEN):
            print(f"[stop] il reel HeyGen di '{slug}' risulta già pubblicato: non lo rifaccio.")
            return 0
    elif formato == FORMATO_VOCE:
        # Dal 10/12/2026 il parlato esce anche come RIFACIMENTO di mezzogiorno
        # (proprietario, 09/12/2026: «sì, prova il parlato a mezzogiorno»):
        # una scheda che ha già il formato 2 può avere il suo parlato, uno.
        if slug in gia_pubblicati(stato, FORMATO_VOCE):
            print(f"[stop] il reel parlato di '{slug}' risulta già pubblicato: non lo rifaccio.")
            return 0
    elif (any(slug in gia_pubblicati(stato, f) for f in (FORMATO, FORMATO_VOCE))
          and not (formato == FORMATO and da_rifare_col_ritmo(stato, slug))):
        print(f"[stop] il reel di '{slug}' (formato 2 o 3) risulta già pubblicato: non lo rifaccio.")
        return 0
    # Un reel ha senso solo per una scheda già uscita nel feed.
    if speciale is None and slug not in {p["slug"] for p in stato["pubblicati"]}:
        print(f"[stop] la scheda '{slug}' non è ancora stata pubblicata come post.")
        return 1
    # RIFACIMENTO: una scheda che ha già il reel del formato 1 può averne
    # uno nuovo nel formato 2 (altre frasi, altre foto, altro ritmo: un
    # video diverso, non lo stesso ripubblicato). Succede SOLO se lo si
    # chiede per nome o con --rifacimento: la cadenza dei rifacimenti è
    # una decisione del proprietario, non di questo file.
    rifacimento = slug in gia_pubblicati(stato)
    if rifacimento:
        print(f"[reel] '{slug}' ha già un reel: questo è il rifacimento")

    nome_file = genera_reel.NOME_FILE if speciale is not None else file_di(scheda)
    print(f"[reel] formato {formato}, file {nome_file}")
    url = f"{P.BASE_PAGES}/tavole/{slug}/{nome_file}"
    P.verifica_immagini_online([url])          # HEAD: accetta anche video/

    token, _ = token_ig.token_corrente()
    me = P.api("GET", "me", token, fields="user_id,username")
    ig_user = me.get("user_id") or me.get("id")
    print(f"[api] account: @{me.get('username')} — token {token_ig.redigi(token)}")

    # Nei rifacimenti niente @: gli account taggati sono già stati avvisati
    # dal carosello e dal primo reel. Una terza notifica per la stessa
    # scheda, da una pagina piccola, è il profilo di un bot (stessa
    # ragione per cui non si sono recuperati i commenti dei reel vecchi).
    didascalia = (speciale["didascalia"] if speciale is not None
                  else contenuti.componi_didascalia_reel(scheda, menzioni=not rifacimento))
    try:
        # share_to_feed=TRUE — decisione del proprietario del 07/10/2026
        # («share_to_feed true, i reel vanno anche nella griglia»), che
        # sostituisce la regola del 04/09/2026 (false, griglia = solo
        # caroselli).
        # Perché: la documentazione Meta dice che con false il reel può
        # apparire SOLO nella scheda Reel, quindi mai nel feed dei follower
        # (dove arrivano i primi «mi piace») e mai fra i reel suggeriti nel
        # feed di chi non ci segue. Dopo il 04/09 la copertura mediana dei
        # reel era scesa da 39 a 17 (anche i caroselli erano calati, da 15
        # a 8: non è tutta colpa di questo parametro, ma nessun numero
        # diceva che aiutasse).
        # NOTA: si decide alla creazione del container e non si cambia
        # dopo. I reel usciti col false restano fuori dalla griglia.
        c = P.api("POST", f"{ig_user}/media", token,
                  media_type="REELS", video_url=url, caption=didascalia,
                  share_to_feed="true")
        # I video ci mettono molto più delle immagini. Questa NON è una
        # riprova su errore: è l'attesa del normale ciclo di vita del
        # container. Se torna ERROR ci si ferma subito.
        P.attendi_container(c["id"], token, tentativi=30)
        r = P.api("POST", f"{ig_user}/media_publish", token, creation_id=c["id"])
    except Exception as e:
        P.segnala_errore(f"reel '{slug}': pubblicazione fallita", str(e))
        print("[stop] UN SOLO TENTATIVO: non riprovo. Aspettare un'ora e capire prima.")
        return 1

    media_id = r["id"]
    v = P.api("GET", media_id, token, fields="id,permalink,media_type,timestamp")
    print(f"[ok] reel pubblicato: {v.get('permalink')} ({v.get('media_type')})")

    # Primo commento con le menzioni.
    #
    # LEZIONE IMPARATA (04/09/2026). Questo blocco c'era in pubblica.py e
    # NON qui: sette reel sono usciti con le menzioni solo in didascalia.
    # Su un reel la didascalia e' ancora meno visibile che su un carosello
    # — sta sotto il video, tagliata dopo due righe — quindi il tag c'era
    # ma la NOTIFICA all'account taggato non partiva. Cioe' esattamente
    # niente: taggare senza notificare non serve a nessuno.
    # La regola 3 diceva gia' «menzioni in didascalia E nel primo
    # commento»: era scritta, e valeva solo per meta' del codice.
    # REGOLA: quando due file pubblicano la stessa cosa in due modi, il
    # secondo non e' finito finche' non fa TUTTO quello che fa il primo.
    # Come nel carosello, il commento non e' critico: se fallisce il reel
    # resta pubblicato e si segnala soltanto.
    try:
        if speciale is not None:
            # Regola 3: menzioni in didascalia E nel primo commento, anche qui.
            tags = " ".join(f"@{h}" for h in speciale.get("menzioni", []))
            commento = f"In questo reel: {tags}" if tags else None
        else:
            commento = None if rifacimento else contenuti.primo_commento(scheda)
        if speciale is not None and not commento:
            print("[ok] nessun commento: contenuto fuori catalogo, non tagga nessuno")
        elif rifacimento:
            print("[ok] nessun commento: rifacimento, gli account sono già stati avvisati")
        elif commento:
            P.api("POST", f"{media_id}/comments", token, message=commento)
            print("[ok] primo commento con menzioni")
        else:
            # LEZIONE IMPARATA (26/09/2026): con l'Ondioline il log non ha
            # scritto niente, perche' quella scheda non tagga nessuno e
            # `commento` era None. Ma chi controlla il run cerca proprio la
            # riga «primo commento con menzioni», e la sua assenza voleva
            # dire due cose opposte: «non c'era nessuno da avvisare» e «il
            # commento non e' partito». Un controllo che non sa distinguere
            # le due non e' un controllo. Adesso il silenzio lo dice il log.
            print("[ok] nessun commento: questa scheda non tagga nessuno")
    except Exception as e:
        P.segnala_errore(f"primo commento fallito per il reel '{slug}'",
                         f"Il reel e' pubblicato ({media_id}); solo il commento e' fallito: {e}")

    stato.setdefault("reel", []).append({
        "slug": slug,
        "formato": formato,
        # Dal 13/10/2026 le battute durano quanto serve a leggerle (i
        # commenti dicevano «troppo veloci»): `metriche.py` li tiene
        # separati dai reel a 2,6 s fissi per poterli confrontare.
        "ritmo": ("heygen" if formato == FORMATO_HEYGEN
                  else "voce" if formato == FORMATO_VOCE else genera_reel.RITMO),
        **({"fuori_catalogo": True} if speciale is not None else {}),
        "quando": dt.datetime.now(dt.timezone.utc).isoformat(),
        "media_id": media_id,
        "permalink": v.get("permalink"),
    })
    P.scrivi_stato(stato, f"stato: reel {slug}")
    return 0


def prossimo_reel(stato=None):
    """La scheda piu' vecchia gia' uscita nel feed che non ha ancora avuto
    nessun reel (di norma quella di ieri sera)."""
    stato = stato or P.leggi_stato()
    fatti = gia_pubblicati(stato)
    for p in stato["pubblicati"]:
        if p["slug"] not in fatti:
            return p["slug"]
    return None


def heygen_in_attesa(stato):
    """La scheda uscita con un reel HeyGen già montato (reel4.mp4 committato
    dalla sessione) e non ancora pubblicato."""
    fatti = gia_pubblicati(stato, FORMATO_HEYGEN)
    for p in stato["pubblicati"]:
        s = next((x for x in contenuti.SCHEDE if x["slug"] == p["slug"]), None)
        if s and p["slug"] not in fatti and heygen_pronto(s):
            return p["slug"]
    return None


def reel_di_oggi(stato=None):
    """Quale reel esce OGGI secondo calendario.py (15/11/2026: post lun-mer-ven,
    reel negli altri giorni, sempre alle 18). Vuoto = oggi niente reel.

    - nei giorni da post niente: il reel della scheda esce il giorno dopo;
    - UN reel al giorno: se oggi ne è già uscito uno, niente (gli inneschi
      sono quattro e ognuno lancia reel.yml);
    - prima il reel della scheda che non l'ha ancora avuto (di norma quella
      di ieri);
    - la domenica, se non c'è da recuperare, il reel HeyGen montato dalla
      sessione; se HeyGen non c'è, un rifacimento, perché la domenica non
      resti muta."""
    import calendario
    stato = stato or P.leggi_stato()
    oggi = P.dt.datetime.now(P.ROMA).date()
    if calendario.cosa_oggi(stato, oggi) == "post":
        return None
    # Il reel della sera esce dopo le 16, mai prima (15/12/2026). Un cron
    # di GitHub in ritardo di ore è partito alle 14:02 e, siccome qui si
    # guardava solo la finestra 12-23, ha pubblicato alle 14:05 il reel
    # dell'MC-505 che doveva uscire alle 18: due reel a mezzogiorno e la
    # sera vuota. Stessa regola del mezzogiorno, rovesciata: ogni passata
    # ha la sua fascia (calendario.ORA_SERA). Il lancio a mano con lo slug
    # esplicito non passa di qui.
    if P.dt.datetime.now(P.ROMA).hour < calendario.ORA_SERA:
        return None
    # Conta solo la passata della SERA: il reel di mezzogiorno (un
    # rifacimento, 20/11/2026) non toglie il posto a quello delle 18.
    if calendario.reel_di_oggi(stato, oggi, "sera"):
        return None
    # UN SOLO TENTATIVO a passata anche con quattro inneschi: se stasera un
    # reel è già fallito dopo l'API, gli altri inneschi non ci riprovano
    # (il budget video lo consumano anche i fallimenti).
    if errore_di_oggi(stato, oggi, "sera"):
        return None
    slug = prossimo_reel(stato)
    if slug:
        return slug
    if oggi.weekday() == calendario.GIORNO_HEYGEN:
        # Terzo ripiego, il parlato (30/12/2026): il 29/12 i rifacimenti sono
        # finiti e l'HeyGen è sospeso fino al 16/01, quindi la domenica
        # sarebbe rimasta vuota senza che nessun errore lo dicesse.
        return (heygen_in_attesa(stato) or prossimo_rifacimento(stato)
                or next(iter(candidati_parlato(stato)), None))
    return None


def errore_di_oggi(stato, oggi, solo_fascia):
    """Vero se oggi, in quella passata, un reel è già fallito dopo l'API."""
    import calendario
    err = stato.get("ultimo_errore") or {}
    return bool(err.get("titolo", "").startswith("reel ") and err.get("quando")
                and calendario.data_italiana(err["quando"]) == oggi
                and calendario.fascia(err["quando"]) == solo_fascia)


def da_rifare_col_ritmo(stato, slug):
    """Vero se la scheda ha SOLO reel del formato 2 a 2,6 s fissi (usciti
    prima del 13/10/2026, senza `ritmo`): niente lettura, niente parlato,
    niente HeyGen. Rifarlo col ritmo di lettura è un video diverso (le
    battute restano sullo schermo il tempo di leggerle: i commenti dicevano
    «troppo veloci»)."""
    suoi = [r for r in stato.get("reel", []) if r["slug"] == slug]
    return (any(r.get("formato") == FORMATO for r in suoi)
            and not any(r.get("ritmo") == genera_reel.RITMO
                        or r.get("formato") in (FORMATO_VOCE, FORMATO_HEYGEN)
                        for r in suoi))


def candidati_rifacimento(stato=None):
    """I rifacimenti possibili, nell'ordine in cui escono.

    Prima le schede che hanno solo il reel del formato 1, poi quelle che
    hanno solo il formato 2 a ritmo fisso. Dentro ciascun gruppo vengono
    avanti quelle col suono vero (`reel_audio`, regola del 17/10/2026), poi
    l'ordine di uscita. Fuori i fuori catalogo (non stanno in `pubblicati`)
    e le schede il cui reel oggi sarebbe HeyGen o parlato: quelli hanno
    un'altra strada."""
    stato = stato or P.leggi_stato()
    nuovi = (gia_pubblicati(stato, FORMATO) | gia_pubblicati(stato, FORMATO_VOCE)
             | gia_pubblicati(stato, FORMATO_HEYGEN))
    con_reel = gia_pubblicati(stato)
    schede = {s["slug"]: s for s in contenuti.SCHEDE}
    primi, secondi = [], []
    for p in stato["pubblicati"]:
        slug = p["slug"]
        s = schede.get(slug)
        if s is None or slug not in con_reel:
            continue        # senza nessun reel è prossimo_reel, non un rifacimento
        if slug not in nuovi:
            primi.append(s)
        elif da_rifare_col_ritmo(stato, slug) and formato_di(s) == FORMATO:
            secondi.append(s)
    chiave = lambda s: not s.get("reel_audio")      # False (col suono) prima
    return [s["slug"] for s in sorted(primi, key=chiave) + sorted(secondi, key=chiave)]


def candidati_parlato(stato=None):
    """I rifacimenti PARLATI di mezzogiorno (prova dal 10/12/2026, due
    settimane, poi si confrontano i numeri col proprietario). Il 09/12 i
    rifacimenti scritti a mezzogiorno erano scesi a 200-300 account
    raggiunti contro i 500-2.100 di fine novembre; il parlato (formato 3)
    sulle schede uscite col solo formato 2 è un video diverso, con Dinamo
    che racconta.

    Entrano le schede già uscite, che hanno un reel, le frasi di Dinamo
    (`reel_voce`) e il suono vero (`contenuti.parlato`), e non hanno ancora
    né il parlato né l'HeyGen. Ordine: dalla scheda andata meglio
    nell'ultima fotografia delle metriche (stesso punteggio di
    scegli_heygen.py), poi le altre in ordine di uscita. Resta fuori la
    prima della classifica HeyGen, che la domenica ha già il suo reel: la
    stessa scheda due volte nella stessa settimana no."""
    import scegli_heygen
    stato = stato or P.leggi_stato()
    fatti = gia_pubblicati(stato, FORMATO_VOCE) | gia_pubblicati(stato, FORMATO_HEYGEN)
    con_reel = gia_pubblicati(stato)
    schede = {s["slug"]: s for s in contenuti.SCHEDE}
    uscite = [p["slug"] for p in stato["pubblicati"]]
    try:
        _, cl = scegli_heygen.classifica()
        ordine = [s for s, _, _ in cl]
    except Exception as e:          # niente metriche: si va in ordine di uscita, e il log lo dice
        print(f"[reel] classifica non disponibile ({e}): parlato in ordine di uscita", file=sys.stderr)
        ordine = []
    riserva = ordine[0] if ordine else None
    ordine += [s for s in uscite if s not in ordine]
    return [s for s in ordine
            if s in schede and s in con_reel and s not in fatti and s != riserva
            and s in uscite and contenuti.parlato(schede[s])]


def prossimo_rifacimento(stato=None):
    """Il primo rifacimento possibile (vedi candidati_rifacimento)."""
    c = candidati_rifacimento(stato)
    return c[0] if c else None


def rifacimento_di_oggi(stato=None):
    """Il reel di MEZZOGIORNO (12:30, tutti i giorni dal 20/11/2026): un
    rifacimento. Vuoto se ne è già uscito uno stamattina, se stamattina è
    già fallito dopo l'API, o se ormai è pomeriggio: un cron in ritardo che
    arriva alle 17 non deve pubblicare a ridosso dell'uscita delle 18."""
    import calendario
    stato = stato or P.leggi_stato()
    ora = P.dt.datetime.now(P.ROMA)
    oggi = ora.date()
    if not (FINESTRA_REEL[0] <= ora.hour < calendario.ORA_SERA):
        return None
    if calendario.mezzogiorno_sospeso(oggi):
        a = calendario.MEZZOGIORNO_SOSPESO[1].strftime("%d/%m")
        print(f"[reel] reel di mezzogiorno sospeso fino al {a} (proprietario, 20/12/2026)", file=sys.stderr)
        return None
    if calendario.reel_di_oggi(stato, oggi, "mezzogiorno"):
        return None
    if errore_di_oggi(stato, oggi, "mezzogiorno"):
        return None
    # Prima il parlato (dal 10/12/2026); se non c'è nessuna scheda con le
    # frasi pronte, il rifacimento scritto di prima: mezzogiorno non resta
    # vuoto perché manca una frase, ma il log lo dice.
    parlati = candidati_parlato(stato)
    if parlati:
        return parlati[0]
    print("[reel] nessuna scheda con le frasi del parlato pronte: rifacimento scritto", file=sys.stderr)
    return prossimo_rifacimento(stato)


if __name__ == "__main__":
    slug = sys.argv[1] if len(sys.argv) > 1 else "--prossimo"
    if slug == "--file":
        # Per reel.yml: quale file serve a questa scheda (reel3.mp4 se
        # parlata, reel2.mp4 se no), senza pubblicare.
        s = next((x for x in contenuti.SCHEDE if x["slug"] == sys.argv[2]), None)
        print(genera_reel.NOME_FILE if s is None else file_di(s))
        raise SystemExit(0)
    if slug == "--quale":
        # Per reel.yml: dice quale scheda toccherebbe, senza pubblicare.
        modo = sys.argv[2] if len(sys.argv) > 2 else "--prossimo"
        if modo == "--rifacimento":
            print(prossimo_rifacimento() or "")
        elif modo == "--prossimo":
            print(prossimo_reel() or "")
        elif modo == "--oggi":
            print(reel_di_oggi() or "")
        elif modo == "--mezzogiorno":
            print(rifacimento_di_oggi() or "")
        else:
            print(modo)
        raise SystemExit(0)
    if slug == "--ricostruire":
        # Per reel.yml: 1 se il reel2.mp4 su disco è quello vecchio a ritmo
        # fisso già pubblicato, e va rifatto prima di pubblicare.
        print("1" if da_rifare_col_ritmo(P.leggi_stato(), sys.argv[2]) else "")
        raise SystemExit(0)
    if slug == "--mezzogiorno":
        slug = rifacimento_di_oggi()
        if slug is None:
            print("[stop] niente reel di mezzogiorno: già uscito, già fallito, fuori orario o niente da rifare.")
            raise SystemExit(0)
        print(f"[reel] reel di mezzogiorno (rifacimento): {slug}")
    if slug == "--rifacimento":
        slug = prossimo_rifacimento()
        if slug is None:
            print("[stop] tutte le schede pubblicate hanno gia' il reel del formato 2.")
            raise SystemExit(0)
        print(f"[reel] rifacimento scelto in automatico: {slug}")
    if slug == "--oggi":
        slug = reel_di_oggi()
        if slug is None:
            print("[stop] oggi non tocca a un reel (calendario.py), o è già uscito.")
            raise SystemExit(0)
        print(f"[reel] reel di oggi: {slug}")
    if slug == "--prossimo":
        slug = prossimo_reel()
        if slug is None:
            print("[stop] tutte le schede pubblicate hanno gia' il loro reel.")
            raise SystemExit(0)
        print(f"[reel] scelto in automatico: {slug}")
    raise SystemExit(main(slug))
