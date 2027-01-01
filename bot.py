
import os
import socket
import struct
import json
from datetime import datetime

import vk_api
from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType


# ==============================
# НАСТРОЙКИ
# ==============================

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

SERVER_IP = "185.169.134.67"
SERVER_PORT = 7777

BOT_NAME = "FUDZIWARA BOT EVOLVE"
RULES_URL = "https://evolve-rp.su/"
MAP_URL = "https://wiki.evolve-rp.ru/tools/gangzones"

STATS_FILE = "stats.json"
LEADERS_FILE = "leaders.json"
ADMINS_FILE = "admins.json"


# ==============================
# VK API
# ==============================

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)


def send_message(peer_id, message):
    chunks = [
        message[i:i + 3500]
        for i in range(0, len(message), 3500)
    ]

    for chunk in chunks:
        vk.messages.send(
            peer_id=peer_id,
            message=chunk,
            random_id=0
        )


# ==============================
# СТАТИСТИКА УЧАСТНИКОВ
# ==============================

def load_stats():
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, dict) else {}
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_stats(stats):
    with open(STATS_FILE, "w", encoding="utf-8") as file:
        json.dump(stats, file, ensure_ascii=False, indent=4)


def count_message(message):
    stats = load_stats()
    user_id = str(message.get("from_id", ""))

    if not user_id.lstrip("-").isdigit():
        return

    stats[user_id] = stats.get(user_id, 0) + 1
    save_stats(stats)


def get_top():
    stats = load_stats()

    if not stats:
        return "📊 Пока нет статистики участников."

    sorted_users = sorted(
        stats.items(),
        key=lambda item: item[1],
        reverse=True
    )[:10]

    result = [
        "🏆 EVOLVE RP | TOP 10",
        "━━━━━━━━━━━━━━━━━━"
    ]

    for place, (user_id, count) in enumerate(sorted_users, 1):
        try:
            user = vk.users.get(
                user_ids=int(user_id)
            )[0]

            name = (
                f"{user['first_name']} "
                f"{user['last_name']}"
            )
        except Exception:
            name = f"ID {user_id}"

        result.append(
            f"{place}. {name}\n"
            f"💬 Сообщений: {count}\n"
        )

    result.append("━━━━━━━━━━━━━━━━━━")
    result.append("💜 FUDZIWARA BOT EVOLVE")

    return "\n".join(result)


# ==============================
# ОНЛАЙН СЕРВЕРА
# ==============================

def get_online():
    try:
        packet = (
            b"SAMP"
            + socket.inet_aton(SERVER_IP)
            + struct.pack("<H", SERVER_PORT)
            + b"i"
        )

        with socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        ) as sock:
            sock.settimeout(3)
            sock.sendto(
                packet,
                (SERVER_IP, SERVER_PORT)
            )
            data, _ = sock.recvfrom(2048)

        if len(data) < 16 or data[10:11] != b"i":
            return "🔴 Не удалось получить данные сервера."

        players = struct.unpack("<H", data[12:14])[0]
        maximum = struct.unpack("<H", data[14:16])[0]

        return (
            "🟢 EVOLVE RP | SERVER ONLINE\n"
            "━━━━━━━━━━━━━━━━━━\n"
            f"👥 Онлайн: {players}/{maximum}\n"
            f"🌐 IP: {SERVER_IP}:{SERVER_PORT}\n"
            "━━━━━━━━━━━━━━━━━━"
        )

    except Exception:
        return "🔴 Сервер не отвечает. Попробуй позже."


# ==============================
# ЛИДЕРЫ БАНД
# ==============================

def get_leaders():
    try:
        with open(
            LEADERS_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        leaders = data.get("leaders", [])

        if not isinstance(leaders, list):
            return "🔴 Ошибка структуры leaders.json."

        if not leaders:
            return "📋 Список лидеров пока пуст."

        leaders = sorted(
            leaders,
            key=lambda item: str(
                item.get("gang", "")
            ).lower()
            if isinstance(item, dict) else ""
        )

        today = datetime.now().date()

        result = [
            "🟣 EVOLVE RP | LEADERS",
            "━━━━━━━━━━━━━━━━━━"
        ]

        for leader in leaders:
            if not isinstance(leader, dict):
                continue

            gang = leader.get("gang", "Не указано")
            nickname = leader.get("nickname", "Не указан")
            warnings = leader.get("warnings", 0)
            start = leader.get("start", "?")
            end = leader.get("end", "?")
            departures = leader.get(
                "departures",
                "Не указано"
            )

            try:
                end_date = datetime.strptime(
                    str(end),
                    "%d.%m.%Y"
                ).date()

                status = (
                    "🟢 Действующий"
                    if end_date >= today
                    else "🔴 Срок завершён"
                )

            except ValueError:
                status = "⚪ Дата не указана"

            result.append(
                f"\n🏢 {gang}\n"
                f"👑 Лидер: {nickname}\n"
                f"📊 Статус: {status}\n"
                f"⚠️ Выговоры: {warnings}\n"
                f"📅 Начало: {start}\n"
                f"📅 Окончание: {end}\n"
                f"📈 Отлёты: {departures}\n"
                "━━━━━━━━━━━━━━━━━━"
            )

        result.append("\n💜 FUDZIWARA BOT EVOLVE")

        return "\n".join(result)

    except FileNotFoundError:
        return "🔴 Файл leaders.json не найден."

    except (
        json.JSONDecodeError,
        TypeError,
        AttributeError
    ):
        return "🔴 Ошибка в leaders.json."


# ==============================
# АДМИНИСТРАЦИЯ
# ==============================

def get_admins():
    try:
        with open(
            ADMINS_FILE,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        admins = data.get("admins", [])

        if not isinstance(admins, list):
            return "🔴 Ошибка структуры admins.json."

        if not admins:
            return "📋 Список администрации пуст."

        admins = sorted(
            admins,
            key=lambda item: item.get("level", 0)
            if isinstance(item, dict) else 0,
            reverse=True
        )

        result = [
            "💜 EVOLVE RP | ADMINISTRATION",
            "━━━━━━━━━━━━━━━━━━",
            "👮 Следящая администрация за криминалом\n"
        ]

        for admin in admins:
            if not isinstance(admin, dict):
                continue

            nickname = admin.get("nickname", "Не указан")
            vk_id = admin.get("vk_id", "Не указан")
            level = admin.get("level", "?")

            result.append(
                f"⭐ {level} уровень\n"
                f"👤 {nickname}\n"
                f"🆔 VK ID: {vk_id}\n"
            )

        result.append("━━━━━━━━━━━━━━━━━━")
        result.append(
            f"👥 Всего администраторов: {len(admins)}"
        )
        result.append("💜 FUDZIWARA BOT EVOLVE")

        return "\n".join(result)

    except FileNotFoundError:
        return "🔴 Файл admins.json не найден."

    except (
        json.JSONDecodeError,
        TypeError,
        AttributeError
    ):
        return "🔴 Ошибка в admins.json."


# ==============================
# СИСТЕМА НОВОСТЕЙ
# ==============================

def get_news(filename, heading, footer):
    try:
        with open(
            filename,
            "r",
            encoding="utf-8"
        ) as file:
            data = json.load(file)

        updates = data.get("updates", [])

        if not isinstance(updates, list):
            return f"🔴 Ошибка структуры {filename}."

        if not updates:
            return "📭 Пока нет новостей."

        result = [
            heading,
            "━━━━━━━━━━━━━━━━━━"
        ]

        for update in reversed(updates):
            if not isinstance(update, dict):
                continue

            title = update.get("title", "Без названия")
            date = update.get("date", "?")
            description = update.get("description", "")

            result.append(
                f"\n📌 {title}\n"
                f"📅 Дата: {date}\n"
                f"📝 {description}\n"
                "━━━━━━━━━━━━━━━━━━"
            )

        result.append(footer)

        return "\n".join(result)

    except FileNotFoundError:
        return f"🔴 Файл {filename} не найден."

    except (
        json.JSONDecodeError,
        TypeError,
        AttributeError
    ):
        return f"🔴 Ошибка в файле {filename}."


def get_updates():
    return get_news(
        "updates.json",
        "📰 EVOLVE RP | NEWS",
        "💜 FUDZIWARA SQUAD"
    )


def get_bot_updates():
    return get_news(
        "botupdates.json",
        "🤖 FUDZIWARA BOT | UPDATES",
        "💜 FUDZIWARA SQUAD"
    )


# ==============================
# КОМАНДЫ
# ==============================

def handle_command(peer_id, text):
    command = text.split()[0].lower()

    if command == "/start":
        send_message(
            peer_id,
            "💜 Добро пожаловать!\n\n"
            "Я — FUDZIWARA BOT EVOLVE.\n"
            "Информационный бот проекта EVOLVE RP.\n\n"
            "Напиши /help для списка команд."
        )

    elif command == "/online":
        send_message(peer_id, get_online())

    elif command == "/stats":
        send_message(
            peer_id,
            "💜 FUDZIWARA BOT EVOLVE\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "🤖 Информационный бот EVOLVE RP.\n"
            "⚙️ Создан для помощи игрокам.\n"
            "👑 Разработчик: FUDZIWARA SQUAD\n"
            "━━━━━━━━━━━━━━━━━━"
        )

    elif command == "/rules":
        send_message(
            peer_id,
            f"📚 ПРАВИЛА EVOLVE RP\n\n{RULES_URL}"
        )

    elif command == "/help":
        send_message(
            peer_id,
            "💜 FUDZIWARA BOT EVOLVE\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "/start — запуск бота\n"
            "/online — онлайн сервера\n"
            "/stats — информация о боте\n"
            "/rules — правила проекта\n"
            "/top — топ участников\n"
            "/leaders — список лидеров банд\n"
            "/admins — администрация проекта\n"
            "/map — актуальная карта гетто\n"
            "/updates — новости EVOLVE RP\n"
            "/botupdates — обновления нашего бота\n"
            "/help — список команд\n"
            "━━━━━━━━━━━━━━━━━━"
        )

    elif command == "/top":
        send_message(peer_id, get_top())

    elif command == "/leaders":
        send_message(peer_id, get_leaders())

    elif command == "/admins":
        send_message(peer_id, get_admins())

    elif command == "/map":
        send_message(
            peer_id,
            "🗺 EVOLVE RP | КАРТА ГЕТТО\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "📍 Актуальная карта территорий:\n"
            f"{MAP_URL}\n"
            "━━━━━━━━━━━━━━━━━━\n"
            "💜 FUDZIWARA BOT EVOLVE"
        )

    elif command == "/updates":
        send_message(peer_id, get_updates())

    elif command == "/botupdates":
        send_message(peer_id, get_bot_updates())


# ==============================
# ЗАПУСК БОТА
# ==============================

print(f"{BOT_NAME} запущен!")

for event in longpoll.listen():

    if event.type == VkBotEventType.MESSAGE_NEW:

        message = event.obj.message
        message_text = message.get("text", "").strip()
        peer_id = message["peer_id"]

        # Игнорируем обычные сообщения
        if not message_text.startswith("/"):
            continue

        count_message(message)
        handle_command(peer_id, message_text)


    
