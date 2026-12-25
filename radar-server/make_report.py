import json
import pathlib

BASE = pathlib.Path(__file__).resolve().parent
SOURCE = BASE / "data" / "top_ideas.json"
OUTPUT = BASE / "data" / "rapport_quotidien.md"


def clean(value):
    return str(value or "").replace("\n", " ").strip()


def main():
    if not SOURCE.exists():
        raise FileNotFoundError("Top 10 introuvable")

    data = json.loads(SOURCE.read_text(encoding="utf-8"))
    ideas = data.get("ideas", [])

    lines = [
        "# Team Studio Radar — Rapport quotidien",
        "",
        "**Date du rapport :** "
        + clean(data.get("report_date", "")),
        "",
        "**Méthode :** classement automatique par règles.",
        "",
        "Les pistes ci-dessous sont des inspirations "
        "génériques à valider, pas des scénarios finalisés.",
        ""
    ]

    if not ideas:
        lines.append("Aucune idée disponible.")
    else:
        for idea in ideas:
            rank = idea.get("rank", "?")
            title = clean(idea.get("title", "Sans titre"))
            url = clean(idea.get("url", ""))
            source = clean(idea.get("source", ""))
            date = clean(idea.get("date", ""))
            mechanism = clean(idea.get("mechanism", ""))
            adaptation = clean(idea.get("adaptation", ""))

            lines.extend([
                "## " + str(rank) + ". " + title,
                "",
                "**Score :** " + str(idea.get("score", 0)),
                "",
                "**Source :** " + source,
                "",
                "**Publication :** " + date,
                "",
                "**Mécanisme :** " + mechanism,
                "",
                "**Piste originale :** "
                + (adaptation or "À développer."),
                "",
                "**Article :** " + url,
                "",
                "---",
                ""
            ])

    OUTPUT.write_text(
        "\n".join(lines),
        encoding="utf-8"
    )

    print("Rapport Markdown créé :", OUTPUT.name)
    print("Idées présentées :", len(ideas))


if __name__ == "__main__":
    main()
