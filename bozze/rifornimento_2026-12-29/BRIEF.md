# Brief comune ai ricercatori (rifornimento del 29/12/2026)

Repo: /home/user/DIVULGA (pagina Instagram ELETTROFONI, schede su strumenti
musicali elettronici, in italiano). Leggi PRIMA: CLAUDE.md (soprattutto
«Come si scrive», «Regole non negoziabili», le regole su foto, Dinamo,
avvertenza, reel_battute, reel_cta «Mandalo a…», reel_audio) e
registrazioni_candidate.md (piste già trovate e SCARTI già fatti: non
rifarli). Modello di scheda completa: in contenuti.py la scheda "ob8"
(cerca `"slug": "ob8"`) col blocco di commenti sopra (fonti campo per
campo, fatti scartati, handle, foto, registrazione). Limiti dei campi:
contenuti.py righe 58-95; `valida_scheda` verso riga 17947.
Elenco macchine già in catalogo (NON rifarle):
  python -c "import contenuti; print(sorted(s['strumento'] for s in contenuti.SCHEDE))"

COMPITO: trovare UNA macchina nuova della tua famiglia che abbia TUTTO:
1. una registrazione LIBERA (CC0, PD, PD Mark, CC BY, CC BY-SA; MAI NC/ND,
   MAI Sampling+) della macchina VERA (non plug-in, non clone, non emulazione,
   non demo di fabbrica, nessun brano protetto dentro), almeno ~20 s
   utilizzabili senza pause. Si parte dalle registrazioni che esistono
   (Freesound, Wikimedia Commons, Internet Archive) e si sceglie la macchina
   dopo. Dal container: archive.org e Freesound (anteprima
   cdn.freesound.org/previews/NNN/ID_UTENTE-hq.mp3, l'indirizzo sta nella
   pagina) si scaricano; upload.wikimedia.org dà 429, prova thumb/transcoded
   o la stessa URL più tardi. User-Agent con contatto generico, es.
   "ElettrofoniBot/1.0 (https://github.com/luigismith/DIVULGA)".
   Scaricala, taglia l'estratto migliore (ffmpeg: `python -c "import
   imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"` se ffmpeg non c'è),
   salvala in assets/audio/<slug>/registrazione.mp3 (estratto 30-45 s), e
   MISURALA: durata, LUFS integrati (filtro ebur128), silenzi
   (silencedetect), e anche con un passa-alto a 300 Hz (come la sente un
   telefono). Scrivi i numeri nel commento.
2. una FOTO libera della macchina vera su Commons (autore + licenza letti
   sulla pagina), scaricata come thumbnail a 1280 o 960 px (larghezze ammesse:
   20,40,60,120,250,330,500,960,1280,1920,3840) da upload.wikimedia.org/.../thumb/
   in assets/foto/<slug>/principale.jpg; se ci sono, 1-2 foto extra (pannello,
   interno, retro) per `foto_extra`. GUARDA le foto (Read sull'immagine) prima
   di scrivere la didascalia: la didascalia descrive ciò che si vede, e la
   macchina più riconoscibile nella foto deve essere quella della scheda.
3. FATTI, ognuno su ≥2 fonti indipendenti lette da te (URL + data 2026-12-29);
   quelli a fonte singola vanno fra i FATTI SCARTATI nel commento. Almeno un
   artista/disco a due fonti per `chi_lusata` (se manca, valuta se la scheda
   regge; «da_ascoltare» si omette se un brano preciso non regge su 2 fonti).
4. Handle Instagram: solo se ufficiale e verificato (link dal sito ufficiale).
   Altrimenti nessuno.

OUTPUT: un file bozze/rifornimento_2026-12-29/<slug>.py che contiene il
blocco di commenti (come sopra la scheda ob8) seguito da
`SCHEDA = { ... }` con TUTTI i campi di una scheda come ob8 (slug, numero:
0 lo metto io, serie, strumento, anno, luogo, costruttore, specifiche,
gancio, sottotitolo, la_macchina, inventore_nome, inventore, come_funziona,
richiami, chi_lusata, menzioni_extra, aneddoto, avvertenza, da_ascoltare se
regge, foto, foto_extra se ci sono, fonti, hashtags (schema fisso di
CLAUDE.md), reel_battute (5, la prima col kick "ELETTROFONI · N. 000"),
reel_cta, reel_audio con file/inizio/autore/licenza/fonte/url/cosa,
verificata: True). NON scrivere `reel_voce`. Scrivi in italiano con la voce
di «Come si scrive» (una persona che parla, opinioni, numeri in cifre,
niente parole vietate, max 1 lineetta lunga e 1 due punti per campo, un
fatto in un campo solo, battute al presente, macchina nominata, «Mandalo a»
una persona vera presa dalla storia). Avvertenza di Dinamo: agganciata a un
fatto tecnico di QUELLA macchina (prova: non si può spostare su un'altra).
Proponi anche il timbro per suoni.VOCE_SCHEDA (guarda le chiavi di VOCI in
suoni.py) in una riga `TIMBRO = "..."`.
Controlla i limiti caricando il file e chiamando contenuti.valida_scheda
sulla tua SCHEDA (aggiungi temporaneamente il timbro a suoni.VOCE_SCHEDA in
memoria, non nel file). NON modificare contenuti.py, suoni.py né altri file
del repo fuori da bozze/rifornimento_2026-12-29/ e assets/*/<slug>/.
NON fare commit né push. Non lanciare workflow GitHub.
Se dopo una ricerca seria nessuna macchina della tua famiglia ha tutto,
scrivi bozze/rifornimento_2026-12-29/<famiglia>_SCARTI.md con cosa hai
provato, e fermati: meglio nessuna scheda che una con un fatto debole.
Riporta alla fine: slug, macchina, registrazione (url, licenza, misure),
foto, i dubbi che restano.

AGGIUNTE del 29/12/2026:
- Leggi anche le sezioni dei rifornimenti del 15/12 e 22/12 in
  registrazioni_candidate.md e bozze/rifornimento_2026-12-15/drum_machine_SCARTI.md.
- Freesound dal container: la pagina del suono dà l'indirizzo dell'anteprima
  (cdn.freesound.org/previews/NNN/ID_UTENTE-hq.mp3), che si scarica (lento).
  archive.org si scarica. Commons: thumb.wikimedia.org regge pochi file con
  pause di 1-2 s; se dà 429 a lungo, NON insistere: scrivi in
  bozze/rifornimento_2026-12-29/<slug>_scarichi.txt una riga «dest url» per
  file mancante e dillo nel rapporto.
- Modello di dossier recente: bozze/rifornimento_2026-12-15/ebow.py.
- Controlla l'estratto anche allo spettrogramma (ffmpeg showspectrumpic) e
  GUARDALO: fischi fissi, buchi, picchi che distorcono.
- Gioca solo nella tua cartella: altri ricercatori lavorano in parallelo.
