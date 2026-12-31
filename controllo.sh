#!/bin/bash
# Il controllo della sera in un comando solo, con pochissimo output (31/12/2026,
# il proprietario: «Riduci al minimo il dispendio di token»). Stampa: uscite di
# oggi, follower, direct (solo il numero, mai chi o cosa), commenti senza risposta.
cd "$(dirname "$0")"; B=claude/italian-instagram-divulgative-p2evx2; R=repos/luigismith/DIVULGA/actions; T=$(mktemp -d)
git pull -q --no-rebase --no-edit origin $B
leggi(){ # workflow, input
  local prima dopo
  prima=$(gh api "$R/workflows/$1.yml/runs?per_page=1" --jq '.workflow_runs[0].id')
  gh api -X POST $R/workflows/$1.yml/dispatches -f ref=$B -f "inputs[$2]=$3" || { echo "$1: lancio fallito"; return; }
  for i in $(seq 40); do sleep 6
    dopo=$(gh api "$R/workflows/$1.yml/runs?per_page=1" --jq '.workflow_runs[0]|"\(.id) \(.status) \(.conclusion)"')
    [ "${dopo%% *}" != "$prima" ] && [[ $dopo == *completed* ]] && break
  done
  [[ $dopo == *"completed success" ]] || echo "$1: non riuscito ($dopo)"
  gh api $R/jobs/$(gh api $R/runs/${dopo%% *}/jobs --jq '.jobs[0].id')/logs 2>/dev/null | sed 's/^[0-9T:.Z-]* //' > $T/$1
}
leggi commenti post 30 & leggi direct ore 26 & wait
python3 - $T <<'P'
import json, sys, re, glob, datetime as dt, zoneinfo
import calendario
T=sys.argv[1]; Z=zoneinfo.ZoneInfo("Europe/Rome"); oggi=dt.datetime.now(Z).date()
s=json.load(open("stato.json")); g=lambda x: dt.datetime.fromisoformat(x["quando"]).astimezone(Z)
for nome in ("pubblicati","reel"):
    for x in s[nome]:
        if g(x).date()==oggi: print("oggi", "post" if nome=="pubblicati" else "reel", g(x).strftime("%H:%M"), x["slug"], x["permalink"])
att=(1,1) if oggi.weekday() in calendario.GIORNI_USCITA else (0,2)
ha=tuple(sum(g(x).date()==oggi for x in s[n]) for n in ("pubblicati","reel"))
print("uscite OK" if ha==att else f"ATTENZIONE uscite: attesi {att[0]} post e {att[1]} reel, usciti {ha[0]} e {ha[1]}")
F=[(f[9:19], json.load(open(f))["account"]["profilo"].get("followers_count")) for f in sorted(glob.glob("metriche/2*.json"))[-4:]]
print("follower", F, "" if F[-1][0]==str(oggi) else "MANCA la fotografia di oggi")
slug={x["permalink"].rstrip("/").split("/")[-1]:x["slug"] for n in ("pubblicati","reel") for x in s[n] if x.get("permalink")}
for l in open(T+"/direct"):
    if l.startswith("[direct]"): print(l.strip()[:120])
visti={str(x.get("id")) for x in json.load(open("risposte.json"))}; L=open(T+"/commenti").read().splitlines(); ini=0
if not any("[presidio]" in l for l in L): print("ATTENZIONE: log dei commenti vuoto")
for i,l in enumerate(L):
    m=re.match(r"\s*id: (\d+)",l)
    if m:
        if m[1] not in visti:
            b=" ".join(x.strip() for x in L[max(ini,i-6):i] if x.strip() and "[presidio]" not in x)
            k=re.search(r"/(?:reel|p)/([^/ ]+)",b); print("COMMENTO",m[1],slug.get(k[1],"?") if k else "?",b[:450])
        ini=i+1
P
rm -rf $T
