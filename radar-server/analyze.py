import json
import pathlib
import re
import html
import unicodedata

BASE = pathlib.Path(__file__).resolve().parent
REPORTS = BASE / "data" / "reports.json"

RULES = [
    {
        "name": "entraide",
        "keywords": [
            "entraide", "solidarite", "sauvetage",
            "secours", "aider", "teamwork", "rescue"
        ],
        "adaptation": (
            "Un membre de la Team Fruitee rencontre "
            "une difficulte. Les autres cherchent ensemble "
            "une solution adaptee et sure."
        )
    },
    {
        "name": "défi",
        "keywords": [
            "defi", "challenge", "mission",
            "competition", "epreuve", "record"
        ],
        "adaptation": (
            "Captain Zest organise un defi collectif. "
            "Un contretemps oblige l'equipe a revoir "
            "sa strategie sans negliger la securite."
        )
    },
    {
        "name": "malentendu",
        "keywords": [
            "malentendu", "quiproquo", "confusion",
            "meprise", "misunderstanding"
        ],
        "adaptation": (
            "Banaboum interprete une consigne de travers. "
            "Le quiproquo declenche une situation comique "
            "avant d'etre clarifie."
        )
    },
    {
        "name": "surprise",
        "keywords": [
            "surprise", "inattendu", "insolite",
            "imprevu", "rebondissement", "unexpected"
        ],
        "adaptation": (
            "Une situation inattendue perturbe "
            "l'organisation du chantier. "
            "La Team Fruitee doit s'adapter."
        )
    },
    {
        "name": "découverte",
        "keywords": [
            "decouverte", "innovation", "invention",
            "exploration", "discovery"
        ],
        "adaptation": (
            "Ananix presente une nouveaute a l'equipe. "
            "Une petite aventure permet d'en expliquer "
            "le fonctionnement."
        )
    },
    {
        "name": "problème à résoudre",
        "keywords": [
            "probleme", "panne", "obstacle",
            "difficulte", "reparation", "problem"
        ],
        "adaptation": (
            "Un probleme interrompt une operation. "
            "L'equipe recherche la cause avant "
            "de choisir une solution sure."
        )
    }
]

SENSITIVE_TERMS = [
    "explosion", "attentat", "meurtre", "deces",
    "mort", "victime", "catastrophe", "guerre",
    "fusillade", "agression", "accident mortel"
]

GENERIC_TERMS = [
    "message de noel", "discours",
    "ceremonie", "festival", "palmares",
    "remise de prix", "voeux de noel"
]

STORY_TERMS = [
    "situation", "aventure", "histoire",
    "incident", "solution", "sauvetage",
    "quiproquo", "imprevu", "defi",
    "invention", "decouverte"
]


def normalize(text):
    text = html.unescape(str(text or ""))
    text = re.sub(r"<[^>]+>", " ", text)
    text = unicodedata.normalize("NFKD", text)
    text = "".join(
        char for char in text
        if not unicodedata.combining(char)
    )
    return text.lower()


def contains_term(text, term):
    pattern = r"\b" + re.escape(term) + r"\b"
    return bool(re.search(pattern, text))


def analyze_item(item):
    title = normalize(item.get("title", ""))
    summary = normalize(item.get("summary", ""))

    if any(contains_term(title, term)
           for term in SENSITIVE_TERMS):
        return "à exclure", "", 0, "Sujet sensible"

    if any(contains_term(title, term)
           for term in GENERIC_TERMS):
        return "à examiner", "", 0, "Actualite generale"

    best_rule = None
    best_score = 0

    for rule in RULES:
        score = 0

        for keyword in rule["keywords"]:
            if contains_term(title, keyword):
                score += 3
            elif contains_term(summary, keyword):
                score += 1

        if score > best_score:
            best_score = score
            best_rule = rule

    if best_rule is None:
        return "à examiner", "", 0, "Aucun mecanisme detecte"

    story_bonus = sum(
        1 for term in STORY_TERMS
        if contains_term(title, term)
    )

    relevance = min(best_score + story_bonus, 10)

    if relevance < 4:
        return (
            "à examiner", "", relevance,
            "Potentiel narratif insuffisant"
        )

    return (
        best_rule["name"],
        best_rule["adaptation"],
        relevance,
        "Piste narrative a valider"
    )


def analyze():
    if not REPORTS.exists():
        print("Aucun rapport à analyser.")
        return

    data = json.loads(REPORTS.read_text(encoding="utf-8"))

    analyzed = 0
    selected = 0
    excluded = 0

    for report in data.get("reports", []):
        for item in report.get("items", []):
            mechanism, adaptation, relevance, reason = (
                analyze_item(item)
            )

            item["mechanism"] = mechanism
            item["adaptation"] = adaptation
            item["relevance"] = relevance
            item["analysis_reason"] = reason

            analyzed += 1

            if mechanism == "à exclure":
                excluded += 1
            elif adaptation:
                selected += 1

    REPORTS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Articles analysés :", analyzed)
    print("Pistes narratives détectées :", selected)
    print("Sujets sensibles exclus :", excluded)
    print("Analyse terminée.")


if __name__ == "__main__":
    analyze()
