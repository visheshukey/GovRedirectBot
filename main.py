from flask import Flask
from threading import Thread
from telegram import Bot, Update, InputFile
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, CallbackContext
import os
import json

app = Flask(__name__)

# --- Flask server (for 24/7 hosting) ---
@app.route("/")
def home():
    return "Gov Redirect Bot Running!"

def run_flask():
    app.run(host="0.0.0.0", port=8080)


# --- Telegram Bot ---
BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = Bot(token=BOT_TOKEN)

# File jaha save honge
if not os.path.exists("data"):
    os.makedirs("data")


def start(update: Update, context: CallbackContext):
    args = context.args

    if len(args) == 0:
        update.message.reply_text("Redirect Bot Active 🔥")
        return

    message_id = args[0]

    file_path = f"data/{message_id}.json"
    if not os.path.exists(file_path):
        update.message.reply_text("❌ Content not found.")
        return

    # Load saved message data
    with open(file_path, "r") as f:
        msg = json.load(f)

    msg_type = msg["type"]

    # Send exact message back
    if msg_type == "text":
        update.message.reply_text(msg["text"])

    elif msg_type == "photo":
        bot.send_photo(
            chat_id=update.message.chat_id,
            photo=open(msg["file"], "rb"),
            caption=msg.get("caption", "")
        )

    elif msg_type == "video":
        bot.send_video(
            chat_id=update.message.chat_id,
            video=open(msg["file"], "rb"),
            caption=msg.get("caption", "")
        )


def save_and_reply(update: Update, context: CallbackContext):
    if update.message.chat_id != ADMIN_ID:
        update.message.reply_text("❌ You are not authorized.")
        return

    msg = update.message
    msg_id = msg.message_id
    file_path = f"data/{msg_id}.json"

    data = {}

    # TEXT
    if msg.text:
        data = {
            "type": "text",
            "text": msg.text
        }

    # PHOTO
    elif msg.photo:
        file = msg.photo[-1].get_file()
        file_name = f"data/{msg_id}.jpg"
        file.download(file_name)

        data = {
            "type": "photo",
            "file": file_name,
            "caption": msg.caption
        }

    # VIDEO
    elif msg.video:
        file = msg.video.get_file()
        file_name = f"data/{msg_id}.mp4"
        file.download(file_name)

        data = {
            "type": "video",
            "file": file_name,
            "caption": msg.caption
        }

    # Save json
    with open(file_path, "w") as f:
        json.dump(data, f)

    # Send redirect link
    bot.send_message(
        chat_id=ADMIN_ID,
        text=f"✅ Redirect Link Ready:\nhttps://t.me/{bot.username}?start={msg_id}"
    )


def run_bot():
    updater = Updater(BOT_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(MessageHandler(Filters.all, save_and_reply))

    updater.start_polling()
    updater.idle()


# --- Run both Flask + Bot ---
Thread(target=run_flask).start()
run_bot()
