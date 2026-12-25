import datetime
import hashlib
import json
import pathlib
from zoneinfo import ZoneInfo

BASE = pathlib.Path(__file__).resolve().parent
OUTPUT = BASE / "data" / "story_ideas.json"

STORIES = [
    {
        "title": "Le mystérieux sac disparu",
        "characters": ["Captain Zest", "Banaboum", "Vigimelon"],
        "setting": "Preparation du chantier",
        "incident": (
            "Un sac de materiau semble avoir disparu "
            "juste avant le debut du travail."
        ),
        "humor": (
            "Banaboum accuse une brouette de l'avoir vole. "
            "Le sac se trouve finalement dans son propre camion."
        ),
        "lesson": "Organisation et verification du materiel.",
        "cliffhanger": (
            "Un bruit etrange provient de la remorque."
        )
    },
    {
        "title": "La couleur impossible",
        "characters": ["Ananix", "Fraisibelle", "Fraizik"],
        "setting": "Preparation des motifs EPDM Boulgom",
        "incident": (
            "Deux fraises imaginent des motifs differents "
            "pour le meme espace."
        ),
        "humor": (
            "Ananix tente de dessiner leurs deux idees "
            "sur une feuille beaucoup trop petite."
        ),
        "lesson": "Preparation des motifs et travail en equipe.",
        "cliffhanger": (
            "Un nouveau dessin apparait sur le plan."
        )
    },
    {
        "title": "Le chantier interdit",
        "characters": ["Vigimelon", "Captain Zest", "Banaboum"],
        "setting": "Securisation d'une aire de jeux",
        "incident": (
            "Un panneau de chantier est mal positionne "
            "et provoque une confusion."
        ),
        "humor": (
            "Banaboum suit les fleches et revient "
            "trois fois au meme endroit."
        ),
        "lesson": "Balisage et controle des acces.",
        "cliffhanger": (
            "Vigimelon remarque une nouvelle anomalie."
        )
    },
    {
        "title": "Le grand concours de taloches",
        "characters": [
            "Captain Zest", "Fraisibelle",
            "Fraizik", "BrocoBoss"
        ],
        "setting": "Finition d'un revetement EPDM Boulgom",
        "incident": (
            "Les deux fraises doivent realiser "
            "un motif soigneusement prepare."
        ),
        "humor": (
            "BrocoBoss organise un concours imaginaire "
            "de gestes elegants, sans interrompre le travail."
        ),
        "lesson": (
            "Precision, coordination et respect "
            "des zones de travail."
        ),
        "cliffhanger": (
            "Un nouveau motif plus complexe est annonce."
        )
    },
    {
        "title": "Le malaxeur qui attendait",
        "characters": ["Ananix", "Banaboum", "Captain Zest"],
        "setting": "Organisation des melanges",
        "incident": (
            "L'equipe prepare le materiel pour "
            "plusieurs petites zones colorees."
        ),
        "humor": (
            "Banaboum presente un minuscule bac "
            "comme s'il s'agissait d'une machine geante."
        ),
        "lesson": (
            "Choisir un materiel adapte "
            "aux quantites et aux operations."
        ),
        "cliffhanger": (
            "Une nouvelle couleur est demandee."
        )
    },
    {
        "title": "La mission du sol noir",
        "characters": [
            "Captain Zest", "Ananix",
            "Fraisibelle", "Vigimelon"
        ],
        "setting": "Preparation avant la couche EPDM Boulgom",
        "incident": (
            "Une partie de l'aire de jeux "
            "n'est pas encore prete pour la suite."
        ),
        "humor": (
            "Ananix sort une loupe gigantesque "
            "pour examiner une toute petite marque."
        ),
        "lesson": (
            "Controle du support et verification "
            "avant de poursuivre les travaux."
        ),
        "cliffhanger": (
            "Captain Zest decouvre un detail inattendu."
        )
    },
    {
        "title": "La brouette des surprises",
        "characters": ["Banaboum", "Fraizik", "Vigimelon"],
        "setting": "Approvisionnement du chantier",
        "incident": (
            "Banaboum doit organiser plusieurs outils "
            "sans encombrer les circulations."
        ),
        "humor": (
            "Il cherche son pinceau pendant que "
            "Fraizik lui montre qu'il le tient deja."
        ),
        "lesson": (
            "Rangement, circulation et prevention "
            "des risques sur le chantier."
        ),
        "cliffhanger": (
            "Une livraison inattendue arrive."
        )
    }
]


def story_order(date_text):
    def key(story):
        value = date_text + "|" + story["title"]
        return hashlib.sha256(
            value.encode("utf-8")
        ).hexdigest()

    return sorted(STORIES, key=key)


def generate():
    today = datetime.datetime.now(
        ZoneInfo("Europe/Paris")
    ).date().isoformat()

    selected = story_order(today)[:5]

    ideas = []

    for index, story in enumerate(selected, start=1):
        ideas.append({
            "rank": index,
            "title": story["title"],
            "characters": story["characters"],
            "setting": story["setting"],
            "incident": story["incident"],
            "humor": story["humor"],
            "lesson": story["lesson"],
            "cliffhanger": story["cliffhanger"],
            "origin": "fiction_originale_par_regles",
            "status": "a_valider"
        })

    result = {
        "date": today,
        "project": "SOLSCITY - La Team Fruitee",
        "method": "moteur_narratif_local",
        "ideas": ideas
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    OUTPUT.write_text(
        json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("Date :", today)
    print("Idees originales generees :", len(ideas))
    print("Fichier :", OUTPUT.name)
    print("Generation terminee.")


if __name__ == "__main__":
    generate()
