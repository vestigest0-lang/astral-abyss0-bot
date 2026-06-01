import telebot
import random
import json
import os
import time

TOKEN = "8987726706:AAHBOgzWSzrGcExeKmEy9B1SndcoV0LT_8c"
bot = telebot.TeleBot(TOKEN)

ADMIN_USERNAME = "hoseinst"

DATA_FILE = "players.json"

# ================= LOAD =================
def load():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {"players": {}, "boss": {"hp": 5000, "active": False}}

def save():
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)

data = load()

# ================= MAPS =================
MAPS = [
    "Frostheim", "Voidbreak Wastes", "Storm Archipelago",
    "Sunken City", "Ember Hollow", "Abyss Market",
    "Celestial Spire", "Dragonnest Peaks",
    "Verdant Vale", "Dread Citadel",
    "Ruins Orion", "Shadow Rift",
    "Crystal Desert", "Iron Forest",
    "Lost Nebula", "Ancient Arena"
]

# ================= CHARACTERS =================
CHARS = [
    "Vaelthryx","Nyxarion","Zephyrelis","Kaelvorith","Aetheryx",
    "Solmyrion","Crytherion","Umbraelis","Vorynthar","Velkryon"
]

# ================= INIT =================
def init(uid):
    if uid not in data["players"]:
        data["players"][uid] = {
            "name": None,
            "character": None,
            "hp": 100,
            "xp": 0,
            "level": 1,
            "zen": 0,
            "inventory": [],
            "map": "Frostheim",
            "combo": 0,
            "last_attack": 0
        }
        save()

def is_admin(msg):
    return msg.from_user.username == ADMIN_USERNAME

# ================= START =================
@bot.message_handler(commands=['start'])
def start(msg):
    uid = str(msg.from_user.id)
    init(uid)

    kb = telebot.types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("🎴 character", "⚔ attack")
    kb.row("🆚 pvp", "👑 boss")
    kb.row("🗺 move", "🖤 black market")
    kb.row("📊 status", "🎒 inv")

    bot.send_message(msg.chat.id, "🌌 ASTRAL ABYSS RPG ONLINE", reply_markup=kb)

# ================= CREATE NAME =================
@bot.message_handler(commands=['create'])
def create(msg):
    uid = str(msg.from_user.id)
    init(uid)

    name = msg.text.replace("/create", "").strip()
    data["players"][uid]["name"] = name
    save()

    bot.send_message(msg.chat.id, f"✔ Name set: {name}")

# ================= CHARACTER =================
@bot.message_handler(func=lambda m: m.text == "🎴 character")
def character(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    if p["character"]:
        return bot.send_message(msg.chat.id, "❌ already chosen")

    p["character"] = random.choice(CHARS)
    save()

    bot.send_message(
        msg.chat.id,
        f"🎴 Awakened: {p['character']}\n🔥 Class unlocked"
    )

# ================= MOVE MAP =================
@bot.message_handler(func=lambda m: m.text == "🗺 move")
def move(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    p["map"] = random.choice(MAPS)
    save()

    bot.send_message(msg.chat.id, f"🗺 You moved to:\n{p['map']}")

# ================= ATTACK + COMBO =================
@bot.message_handler(func=lambda m: m.text == "⚔ attack")
def attack(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    now = time.time()

    if now - p["last_attack"] < 3:
        p["combo"] += 1
    else:
        p["combo"] = 1

    p["last_attack"] = now

    base = random.randint(10, 30)
    dmg = base + (p["combo"] * 5)

    # boss system
    if data["boss"]["active"]:
        data["boss"]["hp"] -= dmg

        reward = dmg // 2
        p["zen"] += reward

        msg_txt = f"""
⚔ COMBO x{p['combo']}
💥 Damage: {dmg}

👹 Boss HP left: {data['boss']['hp']}
💰 Reward: +{reward} Zen
"""
        if data["boss"]["hp"] <= 0:
            data["boss"]["active"] = False
            msg_txt += "\n☠ BOSS DEFEATED!"
    else:
        msg_txt = f"⚔ Training hit\n💥 {dmg}"

    save()
    bot.send_message(msg.chat.id, msg_txt)

# ================= BOSS =================
@bot.message_handler(func=lambda m: m.text == "👑 boss")
def boss(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    if not data["boss"]["active"]:
        data["boss"]["active"] = True
        data["boss"]["hp"] = 5000

    dmg = p["level"] * random.randint(10, 25)
    data["boss"]["hp"] -= dmg

    reward = random.randint(20, 80)
    p["zen"] += reward

    save()

    bot.send_message(
        msg.chat.id,
        f"👹 Boss Fight!\n💥 {dmg} damage\n💰 +{reward} Zen\nHP left: {data['boss']['hp']}"
    )

# ================= BLACK MARKET =================
@bot.message_handler(func=lambda m: m.text == "🖤 black market")
def market(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    items = ["Void Blade", "Shadow Core", "Ancient Relic", "Chaos Katana"]
    item = random.choice(items)

    price = random.randint(50, 200)

    inflation = random.randint(1, 3)
    price *= inflation

    p["inventory"].append(item)
    p["zen"] -= price

    save()

    bot.send_message(
        msg.chat.id,
        f"🖤 BLACK MARKET DEAL\n🎁 {item}\n💰 -{price} Zen"
    )

# ================= STATUS =================
@bot.message_handler(func=lambda m: m.text == "📊 status")
def status(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    bot.send_message(
        msg.chat.id,
        f"""
👤 {p['name']}
🎴 {p['character']}
⭐ Level {p['level']}
❤️ HP {p['hp']}
💰 Zen {p['zen']}
🗺 Map {p['map']}
⚡ Combo {p['combo']}
"""
    )

# ================= INVENTORY =================
@bot.message_handler(func=lambda m: m.text == "🎒 inv")
def inv(msg):
    uid = str(msg.from_user.id)
    p = data["players"][uid]

    bot.send_message(msg.chat.id, "\n".join(p["inventory"]) or "Empty")

# ================= ADMIN GIVE CHARACTER =================
@bot.message_handler(commands=['givechar'])
def givechar(msg):
    if not is_admin(msg):
        return bot.send_message(msg.chat.id, "❌ no permission")

    parts = msg.text.split()
    if len(parts) < 3:
        return bot.send_message(msg.chat.id, "Use: /givechar user_id character")

    target = parts[1]
    char = parts[2]

    init(target)
    data["players"][target]["character"] = char
    save()

    bot.send_message(msg.chat.id, f"✔ given {char} to {target}")

# ================= NPC STORY CHAT =================
@bot.message_handler(func=lambda m: True)
def npc(msg):
    if msg.text.startswith("/"):
        return

    replies = [
        "🌌 The void whispers your name...",
        "⚔ A shadow watches your path...",
        "🖤 The market remembers your debt...",
        "👹 Something stirs in the abyss...",
        "✨ Your destiny is not written yet..."
    ]

    bot.send_message(msg.chat.id, random.choice(replies))

print("🔥 RPG BOT RUNNING...")
bot.infinity_polling()