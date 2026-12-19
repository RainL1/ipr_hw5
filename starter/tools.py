import json
from pathlib import Path

SCHEDULE = json.loads(Path(__file__).with_name("schedule.json").read_text(encoding="utf-8"))


def ping() -> str:
    """Проверить связь с сервером"""
    return "pong"


def lookup_club_room(club_id: str) -> str:
    """Найти аудиторию клуба по точному идентификатору"""
    room = "Клуб не найден"
    for club in SCHEDULE:
        if club["club_id"] == club_id:
            room = club["room"]
            break
    print("lookup_club_room", club_id, room)
    return room
