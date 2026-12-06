"""Statistiques de visites anonymes, affichées dans la page Admin."""
from collections import Counter, defaultdict

import pandas as pd

from ui import st

import database


def afficher():
    st.markdown("### Visites du site (anonymes)")
    visites = database.get_visites()
    if not visites:
        st.info("Aucune visite enregistrée pour l'instant.")
        return
    par_jour = Counter(v.get("jour") for v in visites)
    visiteurs_par_jour = defaultdict(set)
    for v in visites:
        visiteurs_par_jour[v.get("jour")].add(v.get("session"))
    a, b = st.columns(2)
    a.metric("Visiteurs", len({v.get("session") for v in visites}))
    b.metric("Pages vues", len(visites))
    jours = sorted(par_jour)
    st.caption("Visites par jour")
    st.line_chart(pd.DataFrame({"Pages vues": [par_jour[j] for j in jours],
                                "Visiteurs": [len(visiteurs_par_jour[j]) for j in jours]}, index=jours))
    c, d = st.columns(2)
    with c:
        st.caption("Pages les plus vues")
        st.bar_chart(pd.Series(dict(Counter(v.get("page") for v in visites)), name="Vues"))
    with d:
        st.caption("Langues utilisées")
        st.bar_chart(pd.Series(dict(Counter(v.get("langue") for v in visites)), name="Visites"))
    st.caption("Chaque visiteur est compté une fois par page et par session, sans adresse IP ni donnée personnelle.")
