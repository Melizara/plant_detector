"""Ce que l'application affiche pour chaque classe du modèle.

Reprend les données de l'application Flutter (lib/detector.dart) : nom français
de la plante, catégorie et conseils d'entretien, avec en plus le nom français
de la maladie. Les clés sont les libellés de assets/plant_labels.txt.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

PLANTES = {
    "apple": ("Pommier", "Alimentaire"),
    "blueberry": ("Myrtillier", "Alimentaire"),
    "cherry including sour": ("Cerisier", "Alimentaire"),
    "corn maize": ("Maïs", "Industrielle"),
    "grape": ("Vigne", "Alimentaire"),
    "orange": ("Oranger", "Alimentaire"),
    "peach": ("Pêcher", "Alimentaire"),
    "pepper bell": ("Poivron", "Alimentaire"),
    "potato": ("Pomme de terre", "Alimentaire"),
    "raspberry": ("Framboisier", "Alimentaire"),
    "soybean": ("Soja", "Industrielle"),
    "squash": ("Courge", "Alimentaire"),
    "strawberry": ("Fraisier", "Alimentaire"),
    "tomato": ("Tomate", "Alimentaire"),
}

# libellé -> (maladie en français, ensoleillement, sol, arrosage, entretien)
CLASSES: dict[str, tuple[str, str, str, str, str]] = {
    "apple apple scab": ("Tavelure", "Éviter l'humidité prolongée, exposition variable", "Sol bien drainé, éviter l'excès d'humidité", "Réduire l'arrosage pour éviter l'humidité stagnante", "Traitements fongicides, éliminer les feuilles infectées"),
    "apple black rot": ("Pourriture noire", "Plein soleil conseillé pour sécher le feuillage", "Sol bien drainé", "Éviter l'excès d'humidité", "Éliminer les fruits tombés, traitement antifongique"),
    "apple cedar apple rust": ("Rouille du genévrier et du pommier", "Plein soleil pour réduire l'humidité", "Sol bien drainé", "Arrosage modéré, éviter l'humidité sur les feuilles", "Pulvérisation de fongicides, enlever les parties atteintes"),
    "apple healthy": ("", "Soleil partiel à plein soleil", "Sol bien drainé, légèrement acide", "Régulier, surtout pendant la fructification", "Taille annuelle, fertilisation au printemps"),
    "blueberry healthy": ("", "Plein soleil à mi-ombre", "Sol acide, riche en matière organique", "Arrosage régulier, garder le sol humide", "Paillage, apport d'engrais acide en début de saison"),
    "cherry including sour powdery mildew": ("Oïdium", "Plein soleil pour limiter l'humidité", "Sol bien drainé", "Modéré, éviter de mouiller le feuillage", "Traitements antifongiques, enlever les parties malades"),
    "cherry including sour healthy": ("", "Plein soleil", "Sol fertile et bien drainé", "Arrosage régulier, surtout en période sèche", "Taille régulière, fertilisation au printemps"),
    "corn maize cercospora leaf spot gray leaf spot": ("Cercosporiose (tache grise)", "Plein soleil", "Sol léger, bien drainé", "Modéré, éviter l'humidité excessive", "Rotation des cultures, traitements fongicides"),
    "corn maize common rust": ("Rouille commune", "Plein soleil", "Sol bien drainé", "Arrosage modéré", "Traitements antifongiques, éliminer les résidus"),
    "corn maize northern leaf blight": ("Helminthosporiose", "Plein soleil", "Sol fertile et drainé", "Arrosage régulier sans excès", "Traitements fongicides, rotation des cultures"),
    "corn maize healthy": ("", "Plein soleil", "Sol riche, bien drainé", "Arrosage régulier, surtout en période de croissance", "Fertilisation équilibrée, désherbage régulier"),
    "grape black rot": ("Black-rot", "Plein soleil conseillé", "Sol bien drainé", "Éviter l'excès d'humidité", "Traitements antifongiques, éliminer les grappes malades"),
    "grape esca black measles": ("Esca", "Plein soleil", "Sol bien drainé", "Arrosage modéré", "Élagage, traitements phytosanitaires"),
    "grape leaf blight isariopsis leaf spot": ("Brûlure des feuilles (Isariopsis)", "Plein soleil", "Sol fertile et bien drainé", "Éviter l'humidité stagnante", "Traitements antifongiques, éliminer les feuilles malades"),
    "grape healthy": ("", "Plein soleil", "Sol riche et bien drainé", "Arrosage régulier en période sèche", "Taille, fertilisation équilibrée"),
    "orange haunglongbing citrus greening": ("Huanglongbing (verdissement des agrumes)", "Plein soleil", "Sol fertile, bien drainé", "Arrosage modéré", "Contrôle des insectes vecteurs, élimination des arbres infectés"),
    "peach bacterial spot": ("Tache bactérienne", "Plein soleil", "Sol bien drainé", "Éviter l'excès d'humidité", "Traitements bactéricides, éliminer les parties malades"),
    "peach healthy": ("", "Plein soleil", "Sol fertile, bien drainé", "Arrosage régulier", "Taille annuelle, fertilisation"),
    "pepper bell bacterial spot": ("Tache bactérienne", "Plein soleil", "Sol bien drainé", "Modéré, éviter l'humidité stagnante", "Traitements bactéricides, rotation des cultures"),
    "pepper bell healthy": ("", "Plein soleil", "Sol riche, bien drainé", "Arrosage régulier", "Apport d'engrais, paillage"),
    "potato early blight": ("Alternariose", "Plein soleil", "Sol léger, bien drainé", "Éviter l'humidité excessive", "Traitements antifongiques précoces"),
    "potato late blight": ("Mildiou", "Plein soleil", "Sol bien drainé", "Réduire l'arrosage en période humide", "Traitements antifongiques"),
    "potato healthy": ("", "Plein soleil", "Sol fertile, léger et bien drainé", "Arrosage régulier", "Buttage, fertilisation équilibrée"),
    "raspberry healthy": ("", "Plein soleil à mi-ombre", "Sol riche en matière organique", "Arrosage régulier", "Taille, apport d'engrais organique"),
    "soybean healthy": ("", "Plein soleil", "Sol bien drainé, fertile", "Arrosage modéré", "Rotation des cultures, fertilisation équilibrée"),
    "squash powdery mildew": ("Oïdium", "Plein soleil", "Sol bien drainé", "Éviter l'excès d'humidité", "Traitements antifongiques, éliminer les feuilles malades"),
    "strawberry leaf scorch": ("Brûlure des feuilles", "Plein soleil", "Sol fertile, bien drainé", "Arrosage modéré", "Traitements fongicides, enlever les parties atteintes"),
    "strawberry healthy": ("", "Plein soleil", "Sol riche, bien drainé", "Arrosage régulier", "Apport d'engrais organique, paillage"),
    "tomato bacterial spot": ("Tache bactérienne", "Plein soleil", "Sol bien drainé", "Éviter de mouiller le feuillage", "Traitements bactéricides, rotation des cultures"),
    "tomato early blight": ("Alternariose", "Plein soleil", "Sol léger, bien drainé", "Réduire l'humidité sur le feuillage", "Traitements antifongiques précoces"),
    "tomato late blight": ("Mildiou", "Plein soleil", "Sol bien drainé", "Arrosage modéré", "Traitements antifongiques"),
    "tomato leaf mold": ("Cladosporiose", "Plein soleil", "Sol fertile et bien drainé", "Éviter l'humidité stagnante", "Traitements fongicides"),
    "tomato septoria leaf spot": ("Septoriose", "Plein soleil", "Sol bien drainé", "Arrosage modéré, éviter l'humidité", "Traitements fongicides, enlever les feuilles malades"),
    "tomato spider mites two spotted spider mite": ("Acariens (tétranyque à deux points)", "Plein soleil", "Sol bien drainé", "Arrosage régulier", "Traitements acaricides, enlever les parties infectées"),
    "tomato target spot": ("Corynesporiose (tache cible)", "Plein soleil", "Sol bien drainé", "Arrosage modéré", "Traitements fongicides, élimination des feuilles atteintes"),
    "tomato tomato yellow leaf curl virus": ("Virus de l'enroulement jaune (TYLCV)", "Plein soleil", "Sol fertile", "Arrosage modéré", "Élimination des plantes infectées, lutte contre les insectes vecteurs"),
    "tomato tomato mosaic virus": ("Virus de la mosaïque de la tomate", "Plein soleil", "Sol fertile", "Arrosage modéré", "Élimination des plantes malades, désinfection des outils"),
    "tomato healthy": ("", "Plein soleil direct", "Sol riche, bien drainé", "Arrosage au pied, fréquent en été", "Tuteurage, engrais riche en potassium"),
}


@dataclass(frozen=True)
class Diagnostic:
    label: str
    plante: str
    categorie: str
    saine: bool
    maladie: str | None
    ensoleillement: str
    sol: str
    arrosage: str
    entretien: str

    @property
    def titre(self) -> str:
        return f"{self.plante} — {'saine' if self.saine else self.maladie}"

    def to_dict(self) -> dict:
        return asdict(self)


def _plante(label: str) -> tuple[str, str]:
    # Le préfixe le plus long d'abord : « pepper bell » avant « pepper ».
    for prefixe in sorted(PLANTES, key=len, reverse=True):
        if label.startswith(prefixe):
            return PLANTES[prefixe]
    return ("Plante inconnue", "Non classée")


def diagnose(label: str) -> Diagnostic:
    plante, categorie = _plante(label)
    maladie, ensoleillement, sol, arrosage, entretien = CLASSES.get(label, ("", "", "", "", ""))
    saine = label.endswith("healthy")
    return Diagnostic(
        label=label,
        plante=plante,
        categorie=categorie,
        saine=saine,
        maladie=None if saine else (maladie or label),
        ensoleillement=ensoleillement,
        sol=sol,
        arrosage=arrosage,
        entretien=entretien,
    )
