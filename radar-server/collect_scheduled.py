import osi
import datetime
from zoneinfo import ZoneInfo
from radar import collect, read_reports


def main():
    now = datetime.datetime.now(ZoneInfo("Europe/Paris"))
    today = now.date().isoformat()

    if now.hour < 9 and os.getenv("RADAR_TEST") != "1":
        print("Avant 9 h : collecte reportée")
        return

    reports = read_reports().get("reports", [])
    existing = next(
        (r for r in reports if r.get("date") == today),
        None
    )

    if existing and existing.get("items"):
        print("Rapport déjà disponible aujourd'hui")
        return

    print("Démarrage de la collecte :", today)
    collect()


if __name__ == "__main__":
    main()
