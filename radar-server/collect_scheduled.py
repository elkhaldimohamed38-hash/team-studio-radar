import datetime
from zoneinfo import ZoneInfo
from radar import collect, read_reports


def main():
    now = datetime.datetime.now(ZoneInfo('Europe/Paris'))
    today = now.date().isoformat()

    if now.hour < 9:
        print('Avant 9 h : collecte reportée')
        return

    reports = read_reports().get('reports', [])
    if any(r.get('date') == today for r in reports):
        print('Rapport déjà créé aujourd’hui')
        return

    collect()


if __name__ == '__main__':
    main()
