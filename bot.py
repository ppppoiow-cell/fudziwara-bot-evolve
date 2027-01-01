
import os
import socket
import struct
import json
import vk_api

from vk_api.bot_longpoll import VkBotLongPoll, VkBotEventType

# =========================
# НАСТРОЙКИ
# =========================

TOKEN = os.environ["VK_TOKEN"]
GROUP_ID = int(os.environ["GROUP_ID"])

SERVER_IP = "185.169.134.67"
SERVER_PORT = 7777

BOT_NAME = "FUDZIWARA BOT EVOLVE"
RULES_URL = "https://evolve-rp.su/"

STATS_FILE = "stats.json"
LEADERS_FILE = "leaders.json"

# =========================
# ПОДКЛЮЧЕНИЕ VK
# =========================

vk_session = vk_api.VkApi(token=TOKEN)
vk = vk_session.get_api()
longpoll = VkBotLongPoll(vk_session, GROUP_ID)


def send_message(peer_id, message):
    vk.messages.send(
        peer_id=peer_id,
        message=message,
        random_id=0
    )


# =========================
# РЕЙТИНГ УЧАСТНИКОВ
# =========================

def load_stats():
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_stats():
    with open(STATS_FILE, "w", encoding="utf-8") as file:
        json.dump(user_stats, file, ensure_ascii=False, indent=4)


user_stats = load_stats()


def count_message(message):
    user_id = message.get("from_id")
    peer_id = message.get("peer_id")

    if not user_id or user_id < 0:
        return

    chat_stats = user_stats.setdefault(str(peer_id), {})
    chat_stats[str(user_id)] = chat_stats.get(str(user_id), 0) + 1
    save_stats()


def get_top(peer_id):
    chat_stats = user_stats.get(str(peer_id), {})

    if not chat_stats:
        return "🏆 Рейтинг пока пуст!"

    top = sorted(
        chat_stats.items(),
        key=lambda item: item[1],
        reverse=True
    )[:10]

    result = ["🏆 ТОП-10 УЧАСТНИКОВ\n"]
    medals = ["🥇", "🥈", "🥉"]

    for index, (user_id, count) in enumerate(top):
        try:
            profile = vk.users.get(user_ids=user_id)[0]
            name = f"{profile['first_name']} {profile['last_name']}"
        except Exception:
            name = f"ID {user_id}"

        medal = medals[index] if index < 3 else f"{index + 1}."
        result.append(f"{medal} {name} — {count} сообщений")

    result.append("\n🟣 FUDZIWARA BOT EVOLVE")
    return "\n".join(result)


# =========================
# СПИСОК ЛИДЕРОВ
# =========================

def get_leaders():
    try:
        with open(LEADERS_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)

        leaders = data.get("leaders", [])

        if not leaders:
            return "📋 Список лидеров пока пуст."

        result = ["🟣 EVOLVE RP | СПИСОК ЛИДЕРОВ\n"]

        for leader in leaders:
            result.append(
                f"🔹 {leader.get('gang', 'Не указано')}\n"
                f"👑 Лидер: {leader.get('nickname', 'Не указан')}\n"
                f"⚠️ Выговоры: {leader.get('warnings', 0)}\n"
                f"📅 Срок: {leader.get('start', '?')} — "
                f"{leader.get('end', '?')}\n"
                f"📊 Отлёты: {leader.get('departures', 'Не указано')}\n"
            )

        result.append("💜 FUDZIWARA BOT EVOLVE")
        return "\n".join(result)

    except FileNotFoundError:
        return "🔴 Файл leaders.json не найден."

    except json.JSONDecodeError:
        return "🔴 Ошибка формата leaders.json. Проверь JSON."


# =========================
# ОНЛАЙН СЕРВЕРА
# =========================

def get_online():
    try:
        ip_bytes = bytes(map(int, SERVER_IP.split(".")))

        packet = (
            b"SAMP"
            + ip_bytes
            + struct.pack("<H", SERVER_PORT)
            + b"i"
        )

        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.settimeout(4)

        try:
            sock.sendto(packet, (SERVER_IP, SERVER_PORT))
            data, _ = sock.recvfrom(4096)
        finally:
            sock.close()

        if len(data) < 16 or data[10:11] != b"i":
            return "Не удалось получить информацию о сервере."

        password = data[11]
        players = struct.unpack_from("<H", data, 12)[0]
        max_players = struct.unpack_from("<H", data, 14)[0]

        status = "Закрыт паролем" if password else "Открыт"

        return (
            "🟣 FUDZIWARA BOT EVOLVE\n\n"
            "🎮 Сервер: EVOLVE RP\n"
            f"🌐 IP: {SERVER_IP}:{SERVER_PORT}\n"
            f"👥 Онлайн: {players}/{max_players}\n"
            f"🔐 Статус: {status}"
        )

    except socket.timeout:
        return "🔴 Сервер не отвечает на запрос."

    except Exception as error:
        print("Ошибка онлайн:", error)
        return "Не удалось проверить онлайн сервера."


# =========================
# КОМАНДЫ
# =========================

def handle_command(peer_id, text):
    parts = text.strip().split()

    if not parts:
        return

    command = parts[0].lower().split("@")[0]

    if command == "/start":
        send_message(
            peer_id,
            "🟣 ДОБРО ПОЖАЛОВАТЬ!\n\n"
            "Ты используешь FUDZIWARA BOT EVOLVE.\n\n"
            "/online — онлайн сервера\n"
            "/stats — информация о боте\n"
            "/rules — правила проекта\n"
            "/help — список команд\n"
            "/top — рейтинг участников\n"
            "/leaders — список лидеров\n\n"
            "💜 Приятной игры!"
        )

    elif command == "/online":
        send_message(peer_id, get_online())

    elif command == "/stats":
        send_message(
            peer_id,
            "🟣 FUDZIWARA BOT EVOLVE\n\n"
            "Автоматизированный VK-бот для EVOLVE RP.\n\n"
            f"🎮 Сервер: EVOLVE RP\n"
            f"🌐 IP: {SERVER_IP}:{SERVER_PORT}\n"
            "⚙️ Версия: 1.3\n"
            "💜 Разработчик: FUDZIWARA"
        )

    elif command == "/rules":
        send_message(
            peer_id,
            "📜 ПРАВИЛА EVOLVE RP\n\n"
            "Официальный форум проекта:\n"
            + RULES_URL
        )

    elif command == "/help":
        send_message(
            peer_id,
            "🟣 FUDZIWARA BOT EVOLVE\n\n"
            "📋 КОМАНДЫ:\n\n"
            "/start — приветствие\n"
            "/online — онлайн сервера\n"
            "/stats — информация о боте\n"
            "/rules — правила проекта\n"
            "/help — список команд\n"
            "/top — рейтинг участников\n"
            "/leaders — список лидеров\n\n"
            "💜 Приятной игры!"
        )

    elif command == "/top":
        send_message(peer_id, get_top(peer_id))

    elif command == "/leaders":
        send_message(peer_id, get_leaders())


# =========================
# ЗАПУСК
# =========================

print(f"{BOT_NAME} запущен!")

for event in longpoll.listen():

    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.obj.message
        text = message.get("text", "").strip()
        peer_id = message["peer_id"]

        count_message(message)

        if text.startswith("/"):
            handle_command(peer_id, text)


