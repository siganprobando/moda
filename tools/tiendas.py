# Genera t/<código>/index.html para cada revendedora activa, con su nombre,
# frase y foto en la vista previa del enlace (WhatsApp, Facebook, etc.).
import csv, html, io, os, re, shutil, urllib.request
SHEET = "1aMCuSxiBWLtFtxgjPlPUNjTWndZ0kFtvvF9T7qGG7VQ"
BASE = "https://siganprobando.github.io/Destellosshop/"
def hoja(n):
    u = f"https://docs.google.com/spreadsheets/d/{SHEET}/gviz/tq?tqx=out:csv&headers=1&sheet={urllib.parse.quote(n)}"
    return list(csv.reader(io.StringIO(urllib.request.urlopen(u, timeout=30).read().decode("utf-8"))))[1:]
import urllib.parse
def foto(u):
    m = re.search(r"(?:/d/|[?&]id=)([\w-]{20,})", u or "")
    return f"https://lh3.googleusercontent.com/d/{m.group(1)}=w1200" if m else (u if (u or "").startswith("http") else "")
cfg = {str(r[0]).strip().lower(): r[1] for r in hoja("Config") if len(r) > 1}
banner = foto(cfg.get("portada", ""))
out = "t"; shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for r in hoja("Revendedoras"):
    r += [""] * 8
    cod = r[0].strip().lower()
    if not re.fullmatch(r"[a-z0-9-]{2,30}", cod) or r[4].strip().upper() not in ("TRUE", "SI", "SÍ", "1", "VERDADERO"): continue
    nom = r[1].strip() or "Mi tienda"; fr = r[5].strip() or "Mira mi catálogo y haz tu pedido aquí"
    img = foto(r[7]) or foto(r[2]) or banner
    e = lambda x: html.escape(x, quote=True)
    dest = f"../../?t={cod}"
    os.makedirs(f"{out}/{cod}")
    open(f"{out}/{cod}/index.html", "w").write(f"""<!DOCTYPE html><html lang="es"><head><meta charset="UTF-8">
<title>{e(nom)} · Catálogo de ropa</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{e(fr)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{e(nom)}">
<meta property="og:title" content="{e(nom)} · Catálogo de ropa"><meta property="og:description" content="{e(fr)}">
<meta property="og:url" content="{BASE}t/{cod}/">{f'<meta property="og:image" content="{e(img)}">' if img else ''}
<meta name="twitter:card" content="summary_large_image">
<meta http-equiv="refresh" content="0; url={dest}"><script>location.replace("{dest}")</script>
</head><body><a href="{dest}">Abrir {e(nom)}</a></body></html>""")
    print("ok", cod, nom)
