import os
from flask import Flask, request
import telebot
from telebot import types
from datetime import datetime, time

# ================= CONFIG =================
TOKEN = os.environ.get("TOKEN")
SINF_RAHBARI_ID = 1732314424
MAKTAB_NAZORATCHI_ID = 8355611778

VALID_CLASSES = ["8-A","8-B","9-A","9-B","10-A","10-B","11-A"]

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

user_data = {}

# ================= TIME CHECK =================
def is_active_time():
    now = datetime.now().time()
    start = time(7, 30)
    end = time(8, 30)
    return start <= now <= end

# ================= USER FLOW =================
@bot.message_handler(commands=['start'])
def start(message):
    if not is_active_time():
        bot.send_message(message.chat.id,
        "⏰ Bot faqat 07:30–08:30 oralig‘ida ishlaydi.")
        return

    user_data[message.chat.id] = {}
    bot.send_message(message.chat.id,
    "📝 Ism familiyangizni yozing:")

@bot.message_handler(func=lambda m: m.chat.id in user_data and 'name' not in user_data[m.chat.id])
def get_name(message):
    user_data[message.chat.id]['name'] = message.text

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add(types.KeyboardButton("📱 Telefon yuborish", request_contact=True))

    bot.send_message(message.chat.id,
    "📞 Telefonni yuboring:", reply_markup=kb)

@bot.message_handler(content_types=['contact'])
def get_phone(message):
    user_data[message.chat.id]['phone'] = message.contact.phone_number

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for cls in VALID_CLASSES:
        kb.add(types.KeyboardButton(cls))

    bot.send_message(message.chat.id,
    "🏫 Sinfni tanlang:", reply_markup=kb)

@bot.message_handler(func=lambda m: m.text in VALID_CLASSES)
def get_class(message):
    user_data[message.chat.id]['class'] = message.text

    bot.send_message(message.chat.id,
    "✍️ Sabab yozing:", reply_markup=types.ReplyKeyboardRemove())

@bot.message_handler(func=lambda m: m.chat.id in user_data and 'class' in user_data[m.chat.id] and 'reason' not in user_data[m.chat.id])
def get_reason(message):
    user_data[message.chat.id]['reason'] = message.text

    text = (
        f"📌 Kelmagan\n"
        f"👤 {user_data[message.chat.id]['name']}\n"
        f"📞 {user_data[message.chat.id]['phone']}\n"
        f"🏫 {user_data[message.chat.id]['class']}\n"
        f"📝 {user_data[message.chat.id]['reason']}"
    )

    bot.send_message(SINF_RAHBARI_ID, text)
    bot.send_message(MAKTAB_NAZORATCHI_ID, text)

    bot.send_message(message.chat.id, "✅ Yuborildi!")
    del user_data[message.chat.id]

# ================= WEBHOOK =================
@app.route('/')
def home():
    return "Bot ishlayapti 🔥"

@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
    json_str = request.get_data().decode("UTF-8")
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200

if __name__ == "__main__":
    bot.remove_webhook()
    bot.set_webhook(
        url=f"https://bottt.onrender.com/{TOKEN}"
    )
    app.run(host="0.0.0.0",
            port=int(os.environ.get("PORT", 5000)))