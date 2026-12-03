"""Aperçu réaliste des pavés : un petit carrelage de pavés avec joints, relief et grain."""
import hashlib
import math


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex(c):
    return "#%02x%02x%02x" % tuple(max(0, min(255, round(v))) for v in c)


def _melange(h, autre, t):
    a, b = _rgb(h), _rgb(autre)
    return _hex(tuple(a[i] + (b[i] - a[i]) * t for i in range(3)))


def _clair(h, t):
    return _melange(h, "#ffffff", t)


def _fonce(h, t):
    return _melange(h, "#000000", t)


# Gravures des motifs : (largeur, hauteur de la maille, contenu SVG)
_MOTIFS = {
    "briques": (24, 12, '<path d="M0 6H24M12 0V6M6 6V12M18 6V12"/>'),
    "chevrons": (20, 12, '<path d="M0 10L10 2L20 10"/>'),
    "hexagones_motif": (28, 24, '<path d="M7 0H21L28 12L21 24H7L0 12Z"/>'),
    "quadrillage": (16, 16, '<path d="M0 0H16M0 0V16"/>'),
    "losanges": (20, 20, '<path d="M10 0L20 10L10 20L0 10Z"/>'),
    "cercles": (20, 20, '<circle cx="10" cy="10" r="6.5"/>'),
    "opus": (30, 30, '<path d="M0 12H18M18 0V30M18 22H30M8 12V30"/>'),
    "galets": (24, 24, '<ellipse cx="7" cy="7" rx="6" ry="4"/><ellipse cx="18" cy="9" rx="5" ry="4"/><ellipse cx="8" cy="19" rx="5" ry="4"/><ellipse cx="19" cy="20" rx="6" ry="3.5"/>'),
    "spirale": (36, 36, '<circle cx="18" cy="18" r="14"/><circle cx="18" cy="18" r="9"/><circle cx="18" cy="18" r="4"/>'),
    "perso": (14, 14, '<path d="M0 14L14 0"/>'),
}


def _tuiles(forme):
    """Liste des pavés (éléments SVG sans couleur) pour une forme donnée."""
    t = []
    if forme == "rectangle":  # appareillage en quinconce
        w, h, g = 78, 36, 6
        for j in range(6):
            dec = 0 if j % 2 == 0 else (w + g) / 2
            for i in range(-1, 5):
                t.append(f'<rect x="{3 + dec + i * (w + g):.1f}" y="{3 + j * (h + g)}" width="{w}" height="{h}" rx="4"/>')
    elif forme == "hexagone":
        r = 33
        for j in range(5):
            for i in range(-1, 6):
                cx = 30 + i * math.sqrt(3) * r + (math.sqrt(3) * r / 2 if j % 2 else 0)
                cy = 34 + j * 1.5 * r
                pts = " ".join(f"{cx + (r - 3) * math.cos(math.radians(60 * k - 30)):.1f},{cy + (r - 3) * math.sin(math.radians(60 * k - 30)):.1f}" for k in range(6))
                t.append(f'<polygon points="{pts}"/>')
    elif forme in ("hisz", "perso"):  # pavé en forme de H / I
        for j in range(3):
            for i in range(-1, 3):
                x, y = 6 + i * 104 + (52 if j % 2 else 0), 6 + j * 68
                t.append(f'<path d="M{x} {y}H{x + 92}V{y + 20}H{x + 72}V{y + 40}H{x + 92}V{y + 60}H{x}V{y + 40}H{x + 20}V{y + 20}H{x}Z" stroke-linejoin="round"/>')
    else:  # carré
        s, g = 64, 6
        for j in range(4):
            for i in range(5):
                t.append(f'<rect x="{3 + i * (s + g)}" y="{3 + j * (s + g)}" width="{s}" height="{s}" rx="5"/>')
    return t


def apercu_html(titre, forme, couleurs, motif, legende):
    """Retourne le bloc HTML (carte + dessin SVG). `couleurs` : une ou plusieurs couleurs hexadécimales."""
    couleurs = couleurs or ["#5D4037"]
    uid = hashlib.md5(f"{forme}{couleurs}{motif}".encode()).hexdigest()[:6]
    tuiles = _tuiles(forme)
    defs = [f'<filter id="grain{uid}" x="0" y="0" width="100%" height="100%"><feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" seed="4"/>'
            '<feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="table" tableValues="0 0.30"/></feComponentTransfer></filter>']
    for k, c in enumerate(couleurs):
        defs.append(f'<linearGradient id="g{uid}{k}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{_clair(c, 0.22)}"/>'
                    f'<stop offset="0.55" stop-color="{c}"/><stop offset="1" stop-color="{_fonce(c, 0.28)}"/></linearGradient>')
    defs.append(f'<clipPath id="tuiles{uid}">' + "".join(tuiles) + "</clipPath>")
    if motif in _MOTIFS:
        w, h, contenu = _MOTIFS[motif]
        defs.append(f'<pattern id="motif{uid}" width="{w}" height="{h}" patternUnits="userSpaceOnUse"><g fill="none" stroke="#000" stroke-opacity="0.28" stroke-width="1.3">{contenu}</g>'
                    f'<g fill="none" stroke="#fff" stroke-opacity="0.22" stroke-width="1" transform="translate(0.9 0.9)">{contenu}</g></pattern>')
    corps = ['<rect width="100%" height="100%" fill="#c9bba0"/>', '<rect width="100%" height="100%" fill="#000" opacity="0.10"/>']  # joints de sable
    for i, tuile in enumerate(tuiles):
        k = (i * 7 + 3) % len(couleurs)
        bord = _fonce(couleurs[k], 0.45)
        corps.append(tuile.replace("/>", f' fill="url(#g{uid}{k})" stroke="{bord}" stroke-width="1.4"/>', 1))
    corps.append(f'<rect width="100%" height="100%" filter="url(#grain{uid})" clip-path="url(#tuiles{uid})" style="mix-blend-mode:multiply"/>')
    if motif in _MOTIFS:
        corps.append(f'<rect width="100%" height="100%" fill="url(#motif{uid})" clip-path="url(#tuiles{uid})"/>')
    corps.append('<rect x="0" y="0" width="100%" height="100%" fill="none" stroke="#00000033" stroke-width="2"/>')
    svg = (f'<svg viewBox="0 0 330 224" preserveAspectRatio="xMidYMid slice" xmlns="http://www.w3.org/2000/svg" '
           f'style="width:100%;max-width:360px;height:auto;border-radius:12px;box-shadow:0 6px 18px rgba(0,0,0,0.35);display:block;margin:0 auto 12px;">'
           f'<defs>{"".join(defs)}</defs>{"".join(corps)}</svg>')
    return (f'<div class="apercu-pave"><p class="apercu-titre">{titre}</p>{svg}'
            f'<p class="apercu-legende">{legende}</p></div>')
