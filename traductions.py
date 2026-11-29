# Assemble toutes les langues de l'application (textes sans emojis).
from lang_fr import TEXTES as FR
from lang_en import TEXTES as EN
from lang_es import TEXTES as ES
from lang_fon import TEXTES as FON
from lang_yo import TEXTES as YO
from ui import nettoyer_tout

TRADUCTIONS = nettoyer_tout({
    "Français": FR,
    "English": EN,
    "Español": ES,
    "Fon": FON,
    "Yoruba": YO,
})
