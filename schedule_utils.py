
from datetime import datetime

ARABIC_DAYS = [
    "الاثنين",
    "الثلاثاء",
    "الأربعاء",
    "الخميس",
    "الجمعة",
    "السبت",
    "الأحد"
]


def format_slots(slots):
    result = []

    for slot in slots:
        item = dict(slot)

        dt = datetime.strptime(
            item["date"], "%Y-%m-%d"
        )

        item["day"] = ARABIC_DAYS[dt.weekday()]
        result.append(item)

    return result


def test_dates():
    print(format_slots([
        {"date": "2026-12-06", "time": "10:00"},
        {"date": "2026-12-07", "time": "12:00"},
        {"date": "2026-12-12", "time": "12:30"}
    ]))


if __name__ == "__main__":
    test_dates()
