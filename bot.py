import os, subprocess, requests
from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes

TOKEN = os.getenv("BOT_TOKEN")
GROQ_KEY = os.getenv("GROQ_KEY")

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    if "youtube.com" not in text and "youtu.be" not in text:
        await update.message.reply_text("ابعت رابط يوتيوب")
        return
    await update.message.reply_text("بنزل الصوت... استنى")
    try:
        if os.path.exists("lec.mp3"):
            os.remove("lec.mp3")
        subprocess.run(["yt-dlp", "--cookies", "cookies.txt", "-x", "--audio-format", "mp3",
                        "-o", "lec.mp3", "--no-check-certificates", text], check=True)

        await update.message.reply_text("نزل، هلقيت بفرغه بـ Groq...")
        with open("lec.mp3","rb") as f:
            r = requests.post(
                "https://api.groq.com/openai/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {GROQ_KEY}"},
                files={"file": f},
                data={
                    "model": "whisper-large-v3",
                    "language": "ar",
                    "prompt": "محاضرة بالعربية، المصطلحات العلمية بالإنجليزية. حافظ عليها ولا تترجمها. تفريغ حرفي.",
                    "response_format": "text"
                },
                timeout=300
            )
        txt = r.text
        open("lec.txt","w",encoding="utf-8").write(txt)
        await update.message.reply_document(document=open("lec.txt","rb"), filename="transcript.txt")
    except Exception as e:
        await update.message.reply_text(f"فشل: {e}")

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle))
print("البوت شغال...")
app.run_polling()
