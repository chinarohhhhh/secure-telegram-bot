import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from database import (
    init_db,
    add_user,
    approve_user,
    is_user_approved,
    has_user_setup,
)
from crypto_utils import is_valid_public_key

BOT_TOKEN = "8187763156:AAH59QlQkVP5TXsojCJ7xBtywxBERaf-wp4"
ADMIN_ID = 6139234885

logging.basicConfig(level=logging.INFO)

# ---------------- START ----------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    add_user(user.id, user.username or "unknown")

    if not is_user_approved(user.id):
        await update.message.reply_text("Access pending admin approval.")
        return

    if not has_user_setup(user.id):
        await update.message.reply_text(
            "Upload your PUBLIC KEY using:\n\n"
            "/upload_key <PEM_PUBLIC_KEY>"
        )
        return

    await update.message.reply_text(
        "SecureBot Ready.\n\n"
        "/send <user_id> <ciphertext>\n"
        "/inbox\n"
        "/status"
    )

# ---------------- KEY UPLOAD ----------------

async def upload_key(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tid = update.effective_user.id

    if rate_limited(tid):
        await update.message.reply_text("Slow down.")
        return

    pem = update.message.text.replace("/upload_key", "").strip()

    if not is_valid_public_key(pem):
        await update.message.reply_text("Invalid public key.")
        return

    save_public_key(tid, pem)
    await update.message.reply_text("Public key saved. Setup complete.")

# ---------------- SEND ----------------

async def send_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tid = update.effective_user.id

    if rate_limited(tid):
        await update.message.reply_text("Rate limited.")
        return

    try:
        _, target, ciphertext = update.message.text.split(" ", 2)
        target = int(target)
    except:
        await update.message.reply_text("Usage: /send <user_id> <ciphertext>")
        return

    if not get_public_key(target):
        await update.message.reply_text("Recipient has no public key.")
        return

    store_message(tid, target, ciphertext)
    await update.message.reply_text("Encrypted message sent.")

# ---------------- INBOX ----------------

async def inbox(update: Update, context: ContextTypes.DEFAULT_TYPE):
    tid = update.effective_user.id
    messages = get_inbox(tid)

    if not messages:
        await update.message.reply_text("Inbox empty.")
        return

    text = "Inbox:\n\n"
    for sender, cipher, ts in messages:
        text += f"From {sender}:\n{cipher}\n\n"

    await update.message.reply_text(text)

# ---------------- STATUS ----------------

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Status: Active\n"
        "Encryption: Client-side\n"
        "Server: Blind relay\n"
        "Monetization: Disabled"
    )

# ---------------- ADMIN ----------------

async def approve(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return

    try:
        tid = int(context.args[0])
        approve_user(tid)
        await update.message.reply_text("User approved.")
    except:
        await update.message.reply_text("Usage: /approve <telegram_id>")

# ---------------- MAIN ----------------

def main():
    init_db()
    app = ApplicationBuilder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("upload_key", upload_key))
    app.add_handler(CommandHandler("send", send_message))
    app.add_handler(CommandHandler("inbox", inbox))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("approve", approve))

    print("SecureBot running...")
    app.run_polling()

if __name__ == "__main__":
    main()
