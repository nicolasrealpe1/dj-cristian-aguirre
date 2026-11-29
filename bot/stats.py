"""Actualiza cada semana los seguidores de la sección "Comunidad digital".

Lee el número que cada red muestra al público en el perfil (ej. "126K").
Si una red no responde, deja el número anterior.
"""
import re, urllib.request

PERFILES = {
    "ig": ("https://www.instagram.com/cristian_aguirreoficial/", r'content="([\d.,]+\s*[KkMm]?) (?:Followers|seguidores)'),
    "yt": ("https://www.youtube.com/@CristianAguirreOficial", r'"([\d.,]+\s*[KkMm]?)\s*(?:suscriptores|subscribers)"'),
    "fb": ("https://www.facebook.com/cristian.huila", r'([\d.]+)(?:&#xa0;|\s)seguidores'),
    # Para sumar TikTok o Facebook, agregar aquí su enlace y patrón:
    # "tt": ("https://www.tiktok.com/@usuario", r'"followerCount":(\d+)'),
}


def numero(txt):
    t = txt.replace(" ", "").upper()
    mult = 1_000_000 if t.endswith("M") else 1_000 if t.endswith("K") else 1
    t = t.rstrip("KM")
    if mult > 1:
        t = t.replace(",", ".")
    else:
        t = t.replace(",", "").replace(".", "")
    return int(round(float(t) * mult))


def leer(url, patron):
    try:
        html = urllib.request.urlopen(urllib.request.Request(url, headers={"Accept-Language": "es,en", "User-Agent": "curl/8.7.1"}), timeout=30).read().decode("utf-8", "ignore")
        m = re.search(patron, html)
        return numero(m.group(1)) if m else None
    except Exception as e:
        print("error", url, e)
        return None


def corto(n):
    if n >= 1_000_000:
        return f"{int(n/10_000)/100:.2f}".rstrip("0").rstrip(".").replace(".", ",") + " millones"
    return f"{n:,}".replace(",", ".")


def main():
    p = "index.html"
    s = open(p, encoding="utf-8").read()
    actual = {k: int(v) for k, v in re.findall(r'data-k="(\w+)" data-n="(\d+)"', s)}
    nuevo = dict(actual)
    for k, (url, pat) in PERFILES.items():
        n = leer(url, pat)
        print(k, n)
        # se ignoran lecturas absurdas (menos de la mitad de lo que había)
        if n and n > actual.get(k, 0) * 0.5:
            nuevo[k] = n
    nuevo["total"] = sum(v for k, v in nuevo.items() if k != "total")
    if nuevo == actual:
        print("sin cambios")
        return
    for k, v in nuevo.items():
        s = re.sub(rf'data-k="{k}" data-n="\d+"', f'data-k="{k}" data-n="{v}"', s)
    viejo = corto(actual["total"]).split(" ")[0]
    s = s.replace(f"más de {viejo} millones", f"más de {corto(nuevo['total'])}")
    s = s.replace(f"Más de {viejo} millones", f"Más de {corto(nuevo['total'])}")
    open(p, "w", encoding="utf-8").write(s)
    print("actualizado", nuevo)


if __name__ == "__main__":
    main()
