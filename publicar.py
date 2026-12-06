#!/usr/bin/env python3
"""Publica o proximo item da fila no Instagram (@paiefilhonodigital).
Uso: python3 publicar.py carrossel|reel [--teste] [--slug NOME]  (--slug publica esse item fora da fila)
--teste: cria os containers e espera o Instagram aceitar, mas NAO publica.
Variaveis: INSTAGRAM_ACCESS_TOKEN (obrigatoria), IG_USER_ID (obrigatoria),
           REEL_TRIAL (opcional: MANUAL ou SS_PERFORMANCE para Reel de teste).
Reel: reels/<slug>/reel.mp4 + legenda.txt (+ capa.jpg opcional, vira a capa do Reel).
Carrossel: carrosseis/<slug>/slide_1.jpg ... slide_N.jpg + legenda.txt."""
import json, os, re, subprocess, sys, time, datetime, urllib.error, urllib.parse, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
G = "https://graph.facebook.com/v24.0"
TOKEN = os.environ.get("INSTAGRAM_ACCESS_TOKEN") or sys.exit("ERRO: INSTAGRAM_ACCESS_TOKEN ausente")
IG = os.environ.get("IG_USER_ID") or sys.exit("ERRO: IG_USER_ID ausente")
REPO = os.environ.get("GITHUB_REPOSITORY") or subprocess.run(
    ["git", "-C", str(AQUI), "config", "--get", "remote.origin.url"], capture_output=True, text=True
).stdout.strip().split("github.com")[-1].lstrip(":/").removesuffix(".git")


def api(path, data=None, **params):
    url = f"{G}/{path}"
    if data is not None:
        req = urllib.request.Request(url, data=urllib.parse.urlencode(dict(data, access_token=TOKEN)).encode())
    else:
        req = urllib.request.Request(url + "?" + urllib.parse.urlencode(dict(params, access_token=TOKEN)))
    for t in range(3):
        try:
            with urllib.request.urlopen(req, timeout=90) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            msg = e.read().decode()[:400]
            if e.code >= 500 and t < 2:
                time.sleep(10); continue
            sys.exit(f"ERRO API {path}: {msg}")
        except urllib.error.URLError:
            if t < 2:
                time.sleep(10); continue
            raise


def esperar(cid, tentativas=60, pausa=10):
    for _ in range(tentativas):
        st = api(cid, fields="status_code,status")
        if st.get("status_code") == "FINISHED":
            return
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            sys.exit(f"ERRO container {cid}: {st}")
        time.sleep(pausa)
    sys.exit(f"ERRO: container {cid} nao ficou pronto")


def fila(nome):
    vistos, out = set(), []
    for l in (AQUI / nome).read_text().splitlines():
        l = l.strip()
        if l and not l.startswith("#") and l not in vistos:
            vistos.add(l); out.append(l)
    return out


def publicados():
    log = AQUI / "publicados.log"
    return {l.split("\t")[0] for l in log.read_text().splitlines() if l.strip()} if log.exists() else set()


def main():
    tipo = sys.argv[1] if len(sys.argv) > 1 else ""
    if tipo not in ("carrossel", "reel"):
        sys.exit("Uso: publicar.py carrossel|reel [--teste]")
    teste = "--teste" in sys.argv
    if not REPO:
        sys.exit("ERRO: repositorio GitHub nao identificado (sem remote origin)")
    if "--slug" in sys.argv:
        slug = sys.argv[sys.argv.index("--slug") + 1]
        if slug in publicados():
            sys.exit(f"ERRO: {slug} ja foi publicado")
        pend = [slug]
    else:
        pend = [s for s in fila("fila-carrosseis.txt" if tipo == "carrossel" else "fila-reels.txt") if s not in publicados()]
    if not pend:
        print("FILA VAZIA"); return
    slug = pend[0]
    sha = subprocess.run(["git", "-C", str(AQUI), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    pasta = AQUI / ("carrosseis" if tipo == "carrossel" else "reels") / slug
    base = f"https://raw.githubusercontent.com/{REPO}/{sha}/{pasta.relative_to(AQUI).as_posix()}"
    legenda = (pasta / "legenda.txt").read_text().strip()

    if tipo == "carrossel":
        slides = sorted(pasta.glob("slide_*.jpg"), key=lambda p: int(re.findall(r"\d+", p.stem)[0]))
        if not 2 <= len(slides) <= 10:
            sys.exit(f"ERRO: {slug} precisa de 2 a 10 slide_N.jpg")
        filhos = [api(f"{IG}/media", {"image_url": f"{base}/{s.name}", "is_carousel_item": "true"})["id"] for s in slides]
        for f in filhos:
            esperar(f, 30, 5)
        c = api(f"{IG}/media", {"media_type": "CAROUSEL", "children": ",".join(filhos), "caption": legenda})["id"]
        esperar(c, 30, 5)
    else:
        if not (pasta / "reel.mp4").exists():
            sys.exit(f"ERRO: {slug} sem reel.mp4")
        dados = {"media_type": "REELS", "video_url": f"{base}/reel.mp4", "caption": legenda, "share_to_feed": "true"}
        if (pasta / "capa.jpg").exists():
            dados["cover_url"] = f"{base}/capa.jpg"
        if os.environ.get("REEL_TRIAL"):
            dados["trial_params"] = json.dumps({"graduation_strategy": os.environ["REEL_TRIAL"]})
        c = api(f"{IG}/media", dados)["id"]
        esperar(c)

    if teste:
        print(f"TESTE OK {slug}: container {c} pronto, nada publicado"); return
    mid = api(f"{IG}/media_publish", {"creation_id": c})["id"]
    link = api(mid, fields="permalink").get("permalink", "")
    with (AQUI / "publicados.log").open("a") as f:
        f.write(f"{slug}\t{datetime.datetime.now(datetime.timezone.utc).isoformat()}\t{mid}\t{link}\n")
    print(f"PUBLICADO {slug} {link}")


main()
