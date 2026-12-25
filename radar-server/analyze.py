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
            "secours", "aider", "ensemble",
            "help", "rescue", "teamwork"
        ],
        "adaptation": (
            "La Team Fruitee rencontre un obstacle "
            "sur le chantier. Chacun apporte une idee "
            "pour trouver une solution collective."
        )
    },
    {
        "name": "défi",
        "keywords": [
            "defi", "challenge", "mission",
            "competition", "epreuve", "record",
            "challenge", "race"
        ],
        "adaptation": (
            "Captain Zest confie une mission a l'equipe. "
            "Un contretemps complique le travail, "
            "mais la securite reste prioritaire."
        )
    },
    {
        "name": "malentendu",
        "keywords": [
            "malentendu", "quiproquo", "confusion",
            "erreur", "meprise", "mistake",
            "misunderstanding"
        ],
        "adaptation": (
            "Banaboum comprend une consigne de travers. "
            "Le quiproquo provoque une situation comique "
            "avant que l'equipe clarifie le probleme."
        )
    },
    {
        "name": "surprise",
        "keywords": [
            "surprise", "inattendu", "insolite",
            "imprevu", "rebondissement", "unexpected",
            "twist", "surprising"
        ],
        "adaptation": (
            "Une decouverte inattendue bouleverse "
            "le programme de la Team Fruitee. "
            "L'equipe doit improviser sans prendre de risques."
        )
    },
    {
        "name": "découverte",
        "keywords": [
            "decouverte", "innovation", "invention",
            "exploration", "apprendre", "experience",
            "discovery", "innovation"
        ],
        "adaptation": (
            "Ananix fait decouvrir une technique ou "
            "un materiau a l'equipe. Une petite aventure "
            "permet d'en expliquer le principe."
        )
    },
    {
        "name": "problème à résoudre",
        "keywords": [
            "probleme", "panne", "incident",
            "obstacle", "difficulte", "reparation",
            "solution", "problem", "failure"
        ],
        "adaptation": (
            "Un probleme interrompt le chantier. "
            "La Team Fruitee recherche la cause "
            "et choisit une solution adaptee."
        )
    }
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


def detect_mechanism(text):
    normalized = normalize(text)
    best_rule = None
    best_score = 0

    for rule in RULES:
        score = 0

        for keyword in rule["keywords"]:
            pattern = r"\b" + re.escape(keyword) + r"\b"

            if re.search(pattern, normalized):
                score += 1

        if score > best_score:
            best_score = score
            best_rule = rule

    if best_rule is None:
        return "à examiner", ""

    return best_rule["name"], best_rule["adaptation"]


def analyze():
    if not REPORTS.exists():
        print("Aucun rapport à analyser.")
        return

    data = json.loads(REPORTS.read_text(encoding="utf-8"))
    analyzed = 0
    detected = 0

    for report in data.get("reports", []):
        for item in report.get("items", []):
            text = " ".join([
                str(item.get("title", "")),
                str(item.get("summary", ""))
            ])

            mechanism, adaptation = detect_mechanism(text)

            item["mechanism"] = mechanism
            item["adaptation"] = adaptation

            analyzed += 1

            if adaptation:
                detected += 1

    REPORTS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Articles analysés :", analyzed)
    print("Mécanismes détectés :", detected)
    print("Analyse terminée.")


if __name__ == "__main__":
    analyze()
