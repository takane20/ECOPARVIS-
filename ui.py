"""
Interface sobre : retire les emojis de l'application et les remplace,
là où c'est utile, par de petites icônes vectorielles (SVG).

Dans chaque page, on écrit `from ui import st` à la place de `import streamlit as st`.
"""
import re

import streamlit as _st

# ─── Emojis et pictogrammes à retirer ────────────────────────────────────────
_EMOJI = re.compile(
    "[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\u2300-\u23FF\u25A0-\u25FF"
    "\u229E\u3030\u303D\uFE0F\u200D\u20E3]+ ?"
)


def nettoyer_texte(texte):
    """Texte sans emojis (utilisé aussi pour les traductions)."""
    return _EMOJI.sub("", texte).strip() if isinstance(texte, str) else texte


def nettoyer_tout(valeur):
    """Applique nettoyer_texte à un texte, une liste ou un dictionnaire de textes."""
    if isinstance(valeur, str):
        return nettoyer_texte(valeur)
    if isinstance(valeur, list):
        return [nettoyer_tout(v) for v in valeur]
    if isinstance(valeur, dict):
        return {k: nettoyer_tout(v) for k, v in valeur.items()}
    return valeur


# ─── Icônes vectorielles (style trait fin, comme Lucide) ─────────────────────
_ICONES = {
    "feuille": '<path d="M11 20A7 7 0 0 1 9.8 6.1C15.5 5 17 4.48 19 2c1 2 2 4.18 2 8 0 5.5-4.78 10-10 10Z"/><path d="M2 21c0-3 1.85-5.36 5.08-6C9.5 14.52 12 13 13 12"/>',
    "calculatrice": '<rect width="16" height="20" x="4" y="2" rx="2"/><line x1="8" x2="16" y1="6" y2="6"/><path d="M16 10h.01M12 10h.01M8 10h.01M12 14h.01M8 14h.01M16 14h.01M12 18h.01M8 18h.01M16 18h.01"/>',
    "image": '<rect width="18" height="18" x="3" y="3" rx="2" ry="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.086-3.086a2 2 0 0 0-2.828 0L6 21"/>',
    "telephone": '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/>',
    "validation": '<path d="M20 6 9 17l-5-5"/>',
    "alerte": '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/><path d="M12 9v4"/><path d="M12 17h.01"/>',
    "point": '<circle cx="12" cy="12" r="5" fill="currentColor"/>',
    "cercle": '<circle cx="12" cy="12" r="5"/>',
    "etoile": '<polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2" fill="currentColor"/>',
}


def icone(nom, taille=22, couleur="#2E7D32", bloc=False):
    """Retourne une icône SVG prête à être insérée dans du HTML."""
    style = "display:block;margin:0 auto 10px;" if bloc else "display:inline-block;vertical-align:-0.2em;"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{taille}" height="{taille}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{couleur}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" '
            f'style="color:{couleur};{style}">{_ICONES[nom]}</svg>')


# Dans le HTML, certains symboles deviennent de vraies icônes au lieu d'être supprimés
_REMPLACEMENTS_HTML = {
    "✅": icone("validation", 16, "#2E7D32"),
    "🔵": icone("point", 14, "#1565C0"),
    "⚪": icone("cercle", 14, "#9E9E9E"),
    "⭐": icone("etoile", 18, "#F9A825"),
    "⚠️": icone("alerte", 16, "#F9A825"),
    "⚠": icone("alerte", 16, "#F9A825"),
    "♻️": icone("feuille", 18, "#2E7D32"),
    "♻": icone("feuille", 18, "#2E7D32"),
}


def _nettoyer_html(texte):
    for emoji, svg in _REMPLACEMENTS_HTML.items():
        texte = texte.replace(emoji, svg)
    return _EMOJI.sub("", texte)


# ─── Version « sobre » de Streamlit ──────────────────────────────────────────
_TEXTES = {"markdown", "caption", "write", "subheader", "header", "info", "success", "warning", "error"}
_LABELS = {"button", "download_button", "expander", "metric", "text_input", "text_area", "number_input",
           "selectbox", "radio", "slider", "select_slider", "multiselect", "file_uploader"}


class _StSobre:
    def __getattr__(self, nom):
        reel = getattr(_st, nom)
        if nom not in _TEXTES and nom not in _LABELS:
            return reel

        def appel(*args, **kwargs):
            if args and isinstance(args[0], str):
                html = bool(kwargs.get("unsafe_allow_html")) or (nom == "markdown" and len(args) > 1 and args[1] is True)
                args = ((_nettoyer_html(args[0]) if html else nettoyer_texte(args[0])),) + args[1:]
            for cle in ("label", "body"):
                if isinstance(kwargs.get(cle), str):
                    kwargs[cle] = nettoyer_texte(kwargs[cle])
            if isinstance(kwargs.get("caption"), str):
                kwargs["caption"] = nettoyer_texte(kwargs["caption"])
            return reel(*args, **kwargs)

        return appel


st = _StSobre()
