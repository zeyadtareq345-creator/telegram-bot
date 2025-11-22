from pytube import YouTube
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters
import os

TOKEN = os.environ.get("8358997992:AAGTJrX9uG25eGl2oXRWPWMho1TSND6CeUo")  # توكن البوت من متغير البيئة

links = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "أرسل رابط يوتيوب 📌 وسأعطيك خيارات التحميل بجودة الفيديو أو MP3"
    )

async def handle_link(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()
    if "youtu" not in url:
        return await update.message.reply_text("رجاءً أرسل رابط يوتيوب صحيح.")
    
    links[update.effective_user.id] = url
    keyboard = [
        [InlineKeyboardButton("MP3 🎵", callback_data="mp3")],
        [InlineKeyboardButton("360p", callback_data="360p"),
         InlineKeyboardButton("480p", callback_data="480p")],
        [InlineKeyboardButton("720p", callback_data="720p"),
         InlineKeyboardButton("1080p", callback_data="1080p")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text("اختر الجودة أو MP3:", reply_markup=reply_markup)

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    if user_id not in links:
        return await query.edit_message_text("الرابط غير موجود، أرسل رابط أولاً.")
    
    url = links[user_id]
    yt = YouTube(url)
    title = yt.title.replace("/", "_")
    
    await query.edit_message_text("جارِ التحميل… ⏳")
    
    try:
        if query.data == "mp3":
            stream = yt.streams.filter(only_audio=True).first()
            filename = stream.download()
            mp3_name = filename.replace(".mp4", ".mp3")
            os.rename(filename, mp3_name)
            await query.message.reply_audio(audio=open(mp3_name, "rb"))
            os.remove(mp3_name)
        else:
            resolution = query.data
            stream = yt.streams.filter(progressive=True, file_extension="mp4", res=resolution).first()
            if not stream:
                stream = yt.streams.filter(progressive=True, file_extension="mp4").order_by("resolution").desc().first()
            filename = stream.download()
            await query.message.reply_video(video=open(filename, "rb"))
            os.remove(filename)
    except Exception as e:
        await query.message.reply_text(f"حدث خطأ: {e}")

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_link))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()
