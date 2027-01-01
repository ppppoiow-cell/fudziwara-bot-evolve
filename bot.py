import os
import socket
import struct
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
# ПОЛУЧЕНИЕ ОНЛАЙНА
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

    # START
    if command == "/start":
        send_message(
            peer_id,
            "🟣 ДОБРО ПОЖАЛОВАТЬ!\n\n"
            "Ты используешь FUDZIWARA BOT EVOLVE.\n\n"
            "🎮 Возможности бота:\n\n"
            "/online — онлайн сервера\n"
            "/stats — информация о боте\n"
            "/rules — правила проекта\n"
            "/help — список команд\n\n"
            "💜 Приятной игры на EVOLVE RP!"
        )

    # ONLINE
    elif command == "/online":
        send_message(peer_id, get_online())

    # STATS
    elif command == "/stats":
        send_message(
            peer_id,
            "🟣 FUDZIWARA BOT EVOLVE\n\n"
            "Автоматизированный VK-бот для EVOLVE RP.\n\n"
            "🎮 Сервер: EVOLVE RP\n"
            f"🌐 IP: {SERVER_IP}:{SERVER_PORT}\n"
            "⚙️ Версия: 1.1\n"
            "💜 Разработчик: FUDZIWARA"
        )

    # RULES
    elif command == "/rules":
        send_message(
            peer_id,
            "📜 ПРАВИЛА EVOLVE RP\n\n"
            "Официальный форум проекта:\n"
            + RULES_URL
        )

    # HELP
    elif command == "/help":
        send_message(
            peer_id,
            "🟣 FUDZIWARA BOT EVOLVE\n\n"
            "📋 СПИСОК КОМАНД:\n\n"
            "/start — запуск и приветствие\n"
            "/online — онлайн сервера\n"
            "/stats — информация о боте\n"
            "/rules — правила проекта\n"
            "/help — список команд\n\n"
            "💜 Приятной игры на EVOLVE RP!"
        )

# =========================
# ЗАПУСК БОТА
# =========================

print(f"{BOT_NAME} запущен!")

for event in longpoll.listen():

    if event.type == VkBotEventType.MESSAGE_NEW:
        message = event.obj.message

        text = message.get("text", "").strip()
        peer_id = message["peer_id"]

        if text.startswith("/"):
            handle_command(peer_id, text)
