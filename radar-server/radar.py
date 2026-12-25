import datetime
import json
import pathlib
import urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime
from zoneinfo import ZoneInfo

BASE = pathlib.Path(__file__).resolve().parent
DATA = BASE / "data" / "reports.json"
FEEDS = BASE / "feeds.json"


def read_reports():
    if DATA.exists():
        try:
            return json.loads(DATA.read_text(encoding="utf-8"))
        except (ValueError, OSError):
            pass
    return {"format": "team-studio-radar-v1", "reports": []}


def collect():
    today = datetime.datetime.now(
        ZoneInfo("Europe/Paris")
    ).date().isoformat()

    data = read_reports()
    reports = data.setdefault("reports", [])

    report = next(
        (r for r in reports if r.get("date") == today),
        None
    )

    if report is None:
        report = {"date": today, "items": []}
        reports.insert(0, report)

    feeds = json.loads(FEEDS.read_text(encoding="utf-8"))

    active_feeds = [
        feed for feed in feeds
        if feed.get("enabled", True)
    ]

    expected_sources = len(active_feeds)
    successful_sources = 0

    seen = {
        item.get("url", "")
        for previous in reports
        for item in previous.get("items", [])
    }

    now = datetime.datetime.now(datetime.timezone.utc)
    added = 0

    for feed in active_feeds:
        url = feed.get("url", "")

        if not url.startswith("https://"):
            print("Adresse RSS invalide :", feed.get("name", "RSS"))
            continue

        try:
            request = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0"}
            )

            with urllib.request.urlopen(
                request, timeout=15
            ) as response:
                xml_data = response.read(2000000)

            root = ET.fromstring(xml_data)
            successful_sources += 1

            for item in root.findall(".//item")[:50]:
                published = item.findtext("pubDate", "")

                try:
                    published_at = parsedate_to_datetime(published)

                    if published_at.tzinfo is None:
                        continue

                    age = now - published_at

                    if not (
                        datetime.timedelta(0)
                        <= age
                        <= datetime.timedelta(hours=24)
                    ):
                        continue

                except (TypeError, ValueError):
                    continue

                title = item.findtext("title", "").strip()
                link = item.findtext("link", "").strip()

                if not title or not link or link in seen:
                    continue

                seen.add(link)
                report["items"].append({
                    "title": title[:200],
                    "source": feed.get("name", "RSS"),
                    "date": published,
                    "url": link,
                    "summary": item.findtext(
                        "description", ""
                    )[:1200],
                    "mechanism": "",
                    "adaptation": "",
                    "saved": False
                })
                added += 1

        except Exception as error:
            print(
                "Source indisponible :",
                feed.get("name", "RSS"),
                error
            )

    if expected_sources == 0:
        raise RuntimeError("Aucune source RSS active")

    if successful_sources == 0:
        raise RuntimeError("Aucune source RSS accessible")

    report["sources_expected"] = expected_sources
    report["sources_successful"] = successful_sources
    report["complete"] = (
        successful_sources == expected_sources
    )

    data["reports"] = reports[:30]
    DATA.parent.mkdir(parents=True, exist_ok=True)
    DATA.write_text(
        json.dumps(
            data,
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    print("Rapport du :", today)
    print("Sources attendues :", expected_sources)
    print("Sources accessibles :", successful_sources)
    print("Nouveaux articles :", added)
    print("Total du rapport :", len(report["items"]))
    print("Collecte complète :", report["complete"])

    return report["complete"]


if __name__ == "__main__":
    collect()
