import json
import pathlib
import re

BASE = pathlib.Path(__file__).resolve().parent
REPORTS = BASE / "data" / "reports.json"

RULES = [
    (
        "entraide",
        ["help", "rescue", "teamwork", "solidarity",
         "aide", "entraide", "solidarité", "sauvetage"],
        "Un personnage rencontre un obstacle et les autres "
        "trouvent une solution ensemble."
    ),
    (
        "surprise",
        ["surprise", "unexpected", "twist", "reveal",
         "inattendu", "révélation", "rebondissement"],
        "Une situation apparemment simple réserve "
        "un retournement amusant."
    ),
    (
        "défi",
        ["challenge", "competition", "race", "mission",
         "défi", "compétition", "course", "mission"],
        "L'équipe doit relever un défi en respectant "
        "les règles de sécurité."
    ),
    (
        "malentendu",
        ["mistake", "confusion", "misunderstanding",
         "erreur", "confusion", "malentendu"],
        "Un quiproquo provoque une situation comique "
        "avant d'être résolu."
    )
]


def detect_mechanism(text):
    text = text.lower()

    for name, keywords, adaptation in RULES:
        if any(
            re.search(r"\b" + re.escape(word) + r"\b", text)
            for word in keywords
        ):
            return name, adaptation

    return "à examiner", ""


def analyze():
    if not REPORTS.exists():
        print("Aucun rapport à analyser.")
        return

    data = json.loads(REPORTS.read_text(encoding="utf-8"))
    analyzed = 0

    for report in data.get("reports", []):
        for item in report.get("items", []):
            text = " ".join([
                str(item.get("title", "")),
                re.sub(
                    r"<[^>]+>",
                    " ",
                    str(item.get("summary", ""))
                )
            ])

            mechanism, adaptation = detect_mechanism(text)

            item["mechanism"] = mechanism
            item["adaptation"] = adaptation
            analyzed += 1

    REPORTS.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Articles analysés :", analyzed)
    print("Analyse terminée.")


if __name__ == "__main__":
    analyze()
