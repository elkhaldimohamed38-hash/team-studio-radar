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

    if test_mode:
        print("TEST MANUEL : collecte forcée.")
        print("Les anciens articles seront conservés.")

    elif today_report and today_report.get("complete") is True:
        print("Collecte complète déjà effectuée :", today)
        print("Articles :", len(today_report.get("items", [])))
        return

    elif today_report:
        print("Collecte incomplète : nouvelle tentative.")

    else:
        print("Premier lancement du jour :", today)

    complete = collect()

    if complete:
        print("Collecte complète et enregistrée.")
    else:
        print("Collecte partielle enregistrée.")
        print("Nouvelle tentative au prochain lancement.")


if __name__ == "__main__":
    main()
