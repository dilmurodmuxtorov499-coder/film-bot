import telebot
from telebot import types
import http.server
import socketserver
import threading
import os  # Render portini aniqlash uchun shart!

BOT_TOKEN = "8914411188:AAFrTADPJ6crU9KencqVukILTmAEnVLmo1k"
CHANNEL_ID = -1003724494886
CHANNEL_URL = "https://t.me/dimafilm006"
ADMIN_ID = 7930389127

bot = telebot.TeleBot(BOT_TOKEN)

movies_db = {
    "101": ["Qasoskorlar filmi", "BAACAgIAAxkBAAM1"]
}

# Render o'chib qolmasligi uchun haqiqiy moslashtirilgan Web Server qismi
def run_web_server():
    # Render o'zi bergan portni oladi, topilmasa 8000 qiladi
    port = int(os.environ.get("PORT", 8000))
    Handler = http.server.SimpleHTTPRequestHandler
    
    # Port band bo'lsa xato bermasligi uchun sozlama bilan ishga tushiramiz
    socketserver.TCPServer.allow_reuse_address = True
    with socketserver.TCPServer(("", port), Handler) as httpd:
        print(f"Web server running on port {port}")
        httpd.serve_forever()

# Serverni orqa fonda alohida tarmoqda yurgizish
threading.Thread(target=run_web_server, daemon=True).start()

def check_subscription(user_id):
    try:
        member = bot.get_chat_member(chat_id=CHANNEL_ID, user_id=user_id)
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except Exception as e:
        print(f"Xatolik: {e}")
        return False

@bot.message_handler(commands=['start'])
def start_command(message):
    try:
        user_id = message.chat.id
        text = (
            "🎬 **DimaFilm — Premyeralar Portali!**\n"
            "Bu yerda eng so'nggi kinolarni topishingiz mumkin! 🚀\n\n"
            "KINO KODI OLDIDAN ( / ) BELGISINI QO'YIB YUBORING. MASALAN ( /101 )"
        )
        if check_subscription(user_id):
            bot.send_message(user_id, f"Xush kelibsiz! 🎉\n\n{text}")
        else:
            markup = types.InlineKeyboardMarkup()
            btn_sub = types.InlineKeyboardButton(text="Kanalga obuna bo'lish 🪐", url=CHANNEL_URL)
            btn_check = types.InlineKeyboardButton(text="Obunani tekshirish ✅", callback_data="check_sub")
            markup.add(btn_sub)
            markup.add(btn_check)
            bot.send_message(user_id, "Botdan foydalanish uchun kanalga obuna bo'ling! 👇", reply_markup=markup)
    except Exception as e:
        print(f"Error: {e}")

@bot.callback_query_handler(func=lambda call: call.data == "check_sub")
def callback_check_sub(call):
    try:
        user_id = call.from_user.id
        if check_subscription(user_id):
            bot.answer_callback_query(call.id, "Rahmat! 🎉")
            text = "🎬 **DimaFilm**\nKino kodini / belgisi bilan yuboring. Masalan: /101"
            bot.edit_message_text(chat_id=user_id, message_id=call.message.message_id, text=text)
        else:
            bot.answer_callback_query(call.id, "❌ Obuna bo'lmagansiz!", show_alert=True)
    except Exception as e:
        print(f"Error: {e}")

@bot.message_handler(func=lambda message: message.text.startswith('/'))
def get_movie(message):
    try:
        user_id = message.chat.id
        if not check_subscription(user_id):
            start_command(message)
            return
        code = message.text.replace('/', '').strip()
        if code in movies_db:
            caption, video_id = movies_db[code]
            try:
                bot.send_video(user_id, video_id, caption=f"🍿 Kod: {code}\n\n{caption}")
            except Exception as vid_err:
                bot.send_message(user_id, "Kinoni yuborishda xatolik bo'ldi. Video ID xato.")
        else:
            bot.send_message(user_id, "Afsus, bunday kodli kino topilmadi! ❌")
    except Exception as e:
        print(f"Error: {e}")

@bot.message_handler(func=lambda message: True)
def handle_all_messages(message):
    try:
        user_id = message.chat.id
        bot.send_message(user_id, "Kino topish uchun kodni boshiga / belgisini qo'yib yuboring. Masalan: /101")
    except Exception as e:
        print(f"Error: {e}")

print("Bot ishga tushdi...")
try:
    bot.delete_webhook()
except:
    pass

bot.infinity_polling(none_stop=True)
