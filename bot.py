import os
import whisper
import subprocess
from flask import Flask
from threading import Thread
from pyrogram import Client, filters

# --- خدعة البقاء صاحياً لـ Render ---
app_flask = Flask('')
@app_flask.route('/')
def home(): return "Bot is Online!"

def run_flask():
    app_flask.run(host='0.0.0.0', port=8080)

# --- إعدادات البوت مالتك ---
API_ID = 26899070
API_HASH = "5299cfcdeaf7e3239c34f3678c7ed882"
BOT_TOKEN = "8504488353:AAHVS6qYhiyo0srkCbGXV5nyMnEGtaBBHXI"

bot = Client("DevDarvin_Bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# تحميل الموديل (استخدمنا base ليتناسب مع ذاكرة Render المجانية)
model = whisper.load_model("base")

@bot.on_message(filters.video | filters.document)
async def translate_video(client, message):
    status = await message.reply("⏳ جاري التحميل والمعالجة... انتظر ثواني")
    
    path = await message.download()
    audio = "temp_audio.mp3"
    srt = "temp_sub.srt"
    output = "final_video.mp4"

    try:
        # استخراج الصوت
        os.system(f'ffmpeg -i "{path}" -q:a 0 -map a "{audio}" -y')
        
        # الترجمة
        result = model.transcribe(audio, task="translate")
        
        # بناء ملف الـ SRT
        with open(srt, "w", encoding="utf-8") as f:
            for i, s in enumerate(result['segments']):
                f.write(f"{i+1}\n{format_time(s['start'])} --> {format_time(s['end'])}\n{s['text']}\n\n")

        # دمج الترجمة بخط آيفون (تأكد من رفع ملف ios.ttf مع الكود)
        font_style = "force_style='FontName=ios,FontSize=16,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3'"
        os.system(f'ffmpeg -i "{path}" -vf "subtitles={srt}:{font_style}" -c:a copy "{output}" -y')

        await message.reply_video(output, caption="✅ تمت الترجمة تلقائياً")
    except Exception as e:
        await message.reply(f"❌ خطأ: {e}")
    
    # تنظيف
    if os.path.exists(path): os.remove(path)
    if os.path.exists(audio): os.remove(audio)
    if os.path.exists(srt): os.remove(srt)
    if os.path.exists(output): os.remove(output)

def format_time(seconds):
    from datetime import timedelta
    return str(timedelta(seconds=seconds)).replace('.', ',')[:11]

if __name__ == "__main__":
    # تشغيل السيرفر الوهمي في خلفية
    Thread(target=run_flask).start()
    # تشغيل البوت
    print("Bot is running...")
    bot.run()
