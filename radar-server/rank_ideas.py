import datetime
import json
import pathlib
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

BASE = pathlib.Path(__file__).resolve().parent
REPORTS = BASE / "data" / "reports.json"
OUTPUT = BASE / "data" / "top_ideas.json"

PRIORITIES = {
    "entraide": 5,
    "défi": 4,
    "malentendu": 5,
    "surprise": 4,
    "découverte": 4,
    "problème à résoudre": 4
}


def score_item(item, now):
    mechanism = item.get("mechanism", "")
    adaptation = item.get("adaptation", "")

    if mechanism not in PRIORITIES or not adaptation:
        return None

    try:
        published = parsedate_to_datetime(item.get("date", ""))

        if published.tzinfo is None:
            return None

        age = now - published

        if not (
            datetime.timedelta(0)
            <= age
            <= datetime.timedelta(hours=24)
        ):
            return None

    except (TypeError, ValueError):
        return None

    return PRIORITIES[mechanism] + 2


def rank_ideas():
    if not REPORTS.exists():
        raise FileNotFoundError("Rapports introuvables")

    data = json.loads(REPORTS.read_text(encoding="utf-8"))
    reports = data.get("reports", [])

    today = datetime.datetime.now(
        ZoneInfo("Europe/Paris")
    ).date().isoformat()

    current_report = next(
        (report for report in reports
         if report.get("date") == today),
        None
    )

    now = datetime.datetime.now(datetime.timezone.utc)
    candidates = []

    if current_report:
        for item in current_report.get("items", []):
            score = score_item(item, now)

            if score is not None:
                candidates.append((score, item))

    candidates.sort(
        key=lambda entry: entry[0],
        reverse=True
    )

    output = {
        "generated_at": today,
        "report_date": today,
        "method": "classement_par_regles",
        "ideas": []
    }

    for position, (score, item) in enumerate(
        candidates[:10], start=1
    ):
        output["ideas"].append({
            "rank": position,
            "score": score,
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

    print("Rapport du :", today)
    print("Articles pertinents :", len(candidates))
    print("Idées sélectionnées :", len(output["ideas"]))

    if not output["ideas"]:
        print("Aucune idée pertinente aujourd'hui.")


if __name__ == "__main__":
    rank_ideas()
