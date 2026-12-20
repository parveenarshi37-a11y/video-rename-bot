
import os
import telebot
from flask import Flask, request

TOKEN = os.environ["BOT_TOKEN"]
WEBHOOK_URL = os.environ["WEBHOOK_URL"].rstrip("/")

bot = telebot.TeleBot(TOKEN)
app = Flask(__name__)
pending = {}

@bot.message_handler(commands=["start"])
def start(message):
    bot.reply_to(message, "Mujhe video bhejiye.")

@bot.message_handler(content_types=["video", "document"])
def get_video(message):
    file = message.video or message.document
    pending[message.chat.id] = file.file_id
    bot.reply_to(message, "Ab naya naam likhiye.")

@bot.message_handler(func=lambda m: m.chat.id in pending)
def rename(message):
    chat = message.chat.id
    file_id = pending.pop(chat)
    name = message.text.strip()

    info = bot.get_file(file_id)
    data = bot.download_file(info.file_path)

    if "." not in name:
        name += ".mp4"

    bot.send_document(
        chat,
        (name, data),
        caption="Rename complete!"
    )

@app.route("/")
def home():
    return "Bot is running"

@app.route("/" + TOKEN, methods=["POST"])
def webhook():
    update = telebot.types.Update.de_json(
        request.get_data().decode("utf-8")
    )
    bot.process_new_updates([update])
    return "OK"

bot.set_webhook(WEBHOOK_URL + "/" + TOKEN)
