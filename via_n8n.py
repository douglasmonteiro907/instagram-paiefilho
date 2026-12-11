"""Apoio para publicar pelo n8n (workflow mrlWysGWYpzhBTrY, credencial Meta do n8n).
  python3 via_n8n.py preparar [--slug NOME]  -> JSON com slug e params do container REELS (proximo da fila)
  python3 via_n8n.py registrar SLUG MEDIA_ID PERMALINK  -> grava em publicados.log
"""
import datetime, json, subprocess, sys
from pathlib import Path
AQUI = Path(__file__).parent
REPO = "douglasmonteiro907/instagram-paiefilho"

def fila():
    out = []
    for l in (AQUI / "fila-reels.txt").read_text().splitlines():
        l = l.strip()
        if l and not l.startswith("#") and l not in out: out.append(l)
    return out

def publicados():
    log = AQUI / "publicados.log"
    return {l.split("\t")[0] for l in log.read_text().splitlines() if l.strip()} if log.exists() else set()

a = sys.argv[1:]
if a[0] == "preparar":
    if "--slug" in a:
        slug = a[a.index("--slug") + 1]
        if slug in publicados(): sys.exit(f"ERRO: {slug} ja foi publicado")
    else:
        pend = [s for s in fila() if s not in publicados()]
        if not pend: print("FILA VAZIA"); sys.exit(0)
        slug = pend[0]
    sha = subprocess.run(["git", "-C", str(AQUI), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    base = f"https://raw.githubusercontent.com/{REPO}/{sha}/reels/{slug}"
    p = {"media_type": "REELS", "video_url": f"{base}/reel.mp4", "caption": (AQUI / "reels" / slug / "legenda.txt").read_text().strip(), "share_to_feed": "true"}
    if (AQUI / "reels" / slug / "capa.jpg").exists(): p["cover_url"] = f"{base}/capa.jpg"
    print(json.dumps({"slug": slug, "params": p}, ensure_ascii=False))
elif a[0] == "registrar":
    slug, mid, link = a[1:4]
    with (AQUI / "publicados.log").open("a") as f:
        f.write(f"{slug}\t{datetime.datetime.now(datetime.timezone.utc).isoformat()}\t{mid}\t{link}\n")
    print(f"PUBLICADO {slug} {link}")
