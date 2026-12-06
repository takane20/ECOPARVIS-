"""Statistiques de visites anonymes : aucune adresse IP, aucun nom, aucun numéro."""
import uuid

from ui import st

import database

PAGES = ["Accueil", "Calculateur", "Galerie", "Contact", "Historique", "Temoignages", "Admin"]


def compter(menu, langue):
    """Enregistre une visite par page et par session (pas à chaque clic)."""
    if menu == 6:  # la page Admin (toi) n'est pas comptée
        return
    if "visiteur" not in st.session_state:
        st.session_state.visiteur = uuid.uuid4().hex[:12]  # identifiant au hasard, valable le temps de la visite
    vues = st.session_state.setdefault("pages_vues", [])
    if menu in vues:
        return
    vues.append(menu)
    try:
        database.enregistrer_visite(PAGES[menu], langue, st.session_state.visiteur)
    except Exception:
        pass  # le suivi ne doit jamais empêcher l'application de fonctionner
