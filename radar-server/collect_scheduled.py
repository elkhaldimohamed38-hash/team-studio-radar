import os
import datetime
from zoneinfo import ZoneInfo

from radar import collect, read_reports


def main():
    now = datetime.datetime.now(ZoneInfo("Europe/Paris"))
    today = now.date().isoformat()
    test_mode = os.environ.get("RADAR_TEST") == "1"

    if now.hour < 9 and not test_mode:
        print("En attente de 9 h, heure française.")
        return

    data = read_reports()
    reports = data.get("reports", [])

    today_report = next(
        (report for report in reports if report.get("date") == today),
        None
    )

    if today_report and today_report.get("items"):
        print("Rapport déjà disponible pour :", today)
        print("Articles :", len(today_report["items"]))
        return

    print("Collecte en cours pour :", today)
    collect()


if __name__ == "__main__":
    main()
