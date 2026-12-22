
import os
import random
import sqlite3

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

TOKEN = os.environ["BOT_TOKEN"]
DB = "members.db"


def init_db():
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS members (
                chat_id INTEGER,
                user_id INTEGER,
                username TEXT,
                first_name TEXT,
                PRIMARY KEY (chat_id, user_id)
            )
        """)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "😂 Привіт! Я бот вибору ПІДОРА ДНЯ!\n\n"
        "Команди:\n"
        "/join — записатися\n"
        "/leave — вийти зі списку\n"
        "/list — список учасників\n"
        "/choose — вибрати підора дня"
    )


async def join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id

    with sqlite3.connect(DB) as con:
        con.execute(
            "INSERT OR REPLACE INTO members VALUES (?, ?, ?, ?)",
            (chat_id, user.id, user.username, user.first_name)
        )

    await update.message.reply_text(
        f"😂 {user.first_name} записався на вибір!"
    )


async def leave(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    chat_id = update.effective_chat.id

    with sqlite3.connect(DB) as con:
        con.execute(
            "DELETE FROM members WHERE chat_id=? AND user_id=?",
            (chat_id, user.id)
        )

    await update.message.reply_text("Тебе прибрано зі списку!")


async def show_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    with sqlite3.connect(DB) as con:
        rows = con.execute(
            "SELECT first_name FROM members WHERE chat_id=?",
            (chat_id,)
        ).fetchall()

    if not rows:
        await update.message.reply_text(
            "Список порожній! Напишіть /join 😂"
        )
        return

    names = "\n".join(f"• {row[0]}" for row in rows)
    await update.message.reply_text("😂 Учасники:\n\n" + names)


async def choose(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    with sqlite3.connect(DB) as con:
        rows = con.execute(
            "SELECT user_id, username, first_name "
            "FROM members WHERE chat_id=?",
            (chat_id,)
        ).fetchall()

    if not rows:
        await update.message.reply_text(
            "Немає учасників! Спочатку напишіть /join 😂"
        )
        return

    winner = random.choice(rows)
    user_id, username, first_name = winner

    mention = (
        f"@{username}" if username
        else f'<a href="tg://user?id={user_id}">{first_name}</a>'
    )

    await update.message.reply_text(
        f"🏆 ПІДОР ДНЯ 🏆\n\n"
        f"👑 {mention}\n\n"
        f"ХАХАХАХАХА 😂😂😂\n"
        f"Ну ти і лох сьогодні, ти ідеш фармить! ⛏️",
        parse_mode="HTML"
    )


def main():
    init_db()

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("join", join))
    app.add_handler(CommandHandler("leave", leave))
    app.add_handler(CommandHandler("list", show_list))
    app.add_handler(CommandHandler("choose", choose))

    print("BOT IS RUNNING!")

    app.run_polling()


if __name__ == "__main__":
    main()
