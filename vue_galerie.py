"""Page Galerie : toutes les images galerie_*.jpg du dépôt."""
from ui import st

from outils import image_b64, liste_images


def afficher(T):
    st.markdown(f'<div class="section-title">{T["galerie_titre"]}</div>', unsafe_allow_html=True)
    st.write(T["galerie_sous"])
    st.caption("Projet en phase de prototype. Les visuels ci-dessous illustrent la direction esthétique visée, "
               "ce ne sont pas encore des pavés fabriqués par Ecoparvis.")
    chemins = liste_images("galerie")
    if not chemins:
        st.info("Aucune image galerie_*.jpg trouvée dans le dépôt.")
        return
    colonnes = st.columns(3)
    for i, chemin in enumerate(chemins):
        colonnes[i % 3].markdown(f"""
        <div style="margin-bottom:14px;">
            <img src="data:image/jpeg;base64,{image_b64(chemin)}"
                 style="width:100%;border-radius:10px;object-fit:cover;height:180px;
                        box-shadow:0 4px 12px rgba(0,0,0,0.1);" />
            <p style="text-align:center;font-size:12px;color:#8a8a8a;margin-top:4px;">Visuel d'inspiration</p>
        </div>""", unsafe_allow_html=True)
