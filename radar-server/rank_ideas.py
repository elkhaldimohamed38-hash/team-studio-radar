import datetime
import json
import pathlib
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

BASE = pathlib.Path(__file__).resolve().parent
REPORTS = BASE / "data" / "reports.json"
OUTPUT = BASE / "data" / "top_ideas.json"

PRIORITIES = {
    "entraide": 4,
    "défi": 3,
    "malentendu": 3,
    "surprise": 3,
    "à examiner": 0
}


def score_item(item):
    mechanism = item.get("mechanism", "à examiner")
    score = PRIORITIES.get(mechanism, 0)

    if item.get("adaptation"):
        score += 2

    try:
        published = parsedate_to_datetime(item.get("date", ""))
        if published.tzinfo is not None:
            age = (
                datetime.datetime.now(datetime.timezone.utc)
                - published
            )
            if datetime.timedelta(0) <= age <= datetime.timedelta(hours=24):
                score += 2
    except (TypeError, ValueError):
        pass

    return score


def rank_ideas():
    if not REPORTS.exists():
        print("Aucun rapport disponible.")
        return

    data = json.loads(REPORTS.read_text(encoding="utf-8"))
    reports = data.get("reports", [])

    if not reports:
        print("Aucun rapport à classer.")
        return

    latest = max(
        reports,
        key=lambda report: report.get("date", "")
    )

    candidates = latest.get("items", [])
    ranked = sorted(
        candidates,
        key=score_item,
        reverse=True
    )[:10]

    today = datetime.datetime.now(
        ZoneInfo("Europe/Paris")
    ).date().isoformat()

    output = {
        "generated_at": today,
        "report_date": latest.get("date", ""),
        "method": "classement_par_regles",
        "ideas": []
    }

    for position, item in enumerate(ranked, start=1):
        output["ideas"].append({
            "rank": position,
            "score": score_item(item),
            "title": item.get("title", ""),
            "source": item.get("source", ""),
            "date": item.get("date", ""),
            "url": item.get("url", ""),
            "mechanism": item.get("mechanism", ""),
            "adaptation": item.get("adaptation", "")
        })

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("Rapport classé :", latest.get("date", ""))
    print("Idées sélectionnées :", len(ranked))
    print("Classement enregistré :", OUTPUT.name)


if __name__ == "__main__":
    rank_ideas()
