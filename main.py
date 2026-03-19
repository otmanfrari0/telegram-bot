import telebot
from flask import Flask, request
import json

TOKEN = "8182134256:AAEGUU7VgO11sbGHmqadaNSJ5vpXcBoJ46M"
ADMIN_ID = 6176154481

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)

# تحميل المجموعات
try:
    with open("groups.json", "r") as f:
        active_groups = json.load(f)
except:
    active_groups = []

def save():
    with open("groups.json", "w") as f:
        json.dump(active_groups, f)

# webhook
@app.route('/' + TOKEN, methods=['POST'])
def webhook():
    json_str = request.get_data().decode('UTF-8')
    update = telebot.types.Update.de_json(json_str)
    bot.process_new_updates([update])
    return "OK", 200

@app.route('/')
def index():
    return "Bot is running"

# تفعيل فمجموعة
@bot.message_handler(commands=['on'])
def enable(message):
    if message.from_user.id != ADMIN_ID:
        return
    gid = message.chat.id
    if gid not in active_groups:
        active_groups.append(gid)
        save()
        bot.send_message(gid, "✅ تم تفعيل البوت هنا")

# إيقاف فمجموعة
@bot.message_handler(commands=['off'])
def disable(message):
    if message.from_user.id != ADMIN_ID:
        return
    gid = message.chat.id
    if gid in active_groups:
        active_groups.remove(gid)
        save()
        bot.send_message(gid, "❌ تم إيقاف البوت هنا")

# لائحة المجموعات
@bot.message_handler(commands=['groups'])
def groups(message):
    if message.from_user.id != ADMIN_ID:
        return
    if not active_groups:
        bot.send_message(message.chat.id, "⚠️ ما كاين حتى مجموعة")
        return
    text = "\n".join(str(g) for g in active_groups)
    bot.send_message(message.chat.id, "📋 المجموعات:\n" + text)

# إيقاف مجموعة من الخاص
@bot.message_handler(commands=['stopgroup'])
def stop_group(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        gid = int(message.text.split()[1])
    except:
        bot.send_message(message.chat.id, "❌ استعمل: /stopgroup ID")
        return

    if gid in active_groups:
        active_groups.remove(gid)
        save()
        bot.send_message(message.chat.id, f"❌ توقف فـ {gid}")
    else:
        bot.send_message(message.chat.id, "⚠️ ما مفعلش فيها")

# رد فالمجموعات
@bot.message_handler(func=lambda m: True)
def work(message):
    if message.chat.id not in active_groups:
        return
    bot.send_message(message.chat.id, "🤖 البوت خدام هنا")

# تشغيل webhook
bot.remove_webhook()
bot.set_webhook(url="https://YOUR-APP-URL/" + TOKEN)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)