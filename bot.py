import os
import whisper
import subprocess
from flask import Flask
from threading import Thread
from pyrogram import Client, filters

# --- نظام البقاء صاحياً لـ Render (Keep-Alive) ---
app_flask = Flask('')
@app_flask.route('/')
def home(): return "Bot is running 24/7!"

def run_flask():
    app_flask.run(host='0.0.0.0', port=8080)

# --- معلومات الحساب مالتك ---
API_ID = 26899070
API_HASH = "5299cfcdeaf7e3239c34f3678c7ed882"
BOT_TOKEN = "8504488353:AAHVS6qYhiyo0srkCbGXV5nyMnEGtaBBHXI"

bot = Client("DevDarvin_AutoBot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

# تحميل موديل Whisper (النسخة base مناسبة جداً لسيرفرات Render المجانية)
model = whisper.load_model("base")

@bot.on_message(filters.video | filters.document)
async def handle_video(client, message):
    # التأكد أن الملف فيديو
    if message.document and not message.document.mime_type.startswith("video/"):
        return

    status = await message.reply("⏳ جاري معالجة الفيديو تلقائياً... انتظر ثواني")
    
    video_path = await message.download()
    audio_path = "temp_audio.mp3"
    srt_path = "temp_sub.srt"
    output_video = "translated_video.mp4"

    try:
        # 1. استخراج الصوت من الفيديو
        os.system(f'ffmpeg -i "{video_path}" -q:a 0 -map a "{audio_path}" -y')
        
        # 2. الترجمة بالذكاء الاصطناعي (تحويل أي لغة للعربي مباشرة)
        result = model.transcribe(audio_path, task="translate")
        
        # 3. توليد ملف الترجمة النصي (SRT)
        with open(srt_path, "w", encoding="utf-8") as f:
            for i, segment in enumerate(result['segments']):
                start = format_time(segment['start'])
                end = format_time(segment['end'])
                f.write(f"{i+1}\n{start} --> {end}\n{segment['text']}\n\n")

        # 4. دمج الترجمة بالفيديو (استخدام الخط الافتراضي مع تنسيق واضح)
        # جعلنا الخط أبيض بحدود سوداء FontSize=18 ليكون واضحاً جداً
        font_style = "force_style='FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=3,Shadow=1'"
        cmd = f'ffmpeg -i "{video_path}" -vf "subtitles={srt_path}:{font_style}" -c:a copy "{output_video}" -y'
        os.system(cmd)

        # 5. إرسال النتيجة للمستخدم
        await message.reply_video(output_video, caption="✅ تمت الترجمة تلقائياً بنجاح")
        
    except Exception as e:
        await message.reply(f"❌ حدث خطأ أثناء المعالجة: {str(e)}")
    
    # تنظيف الملفات المؤقتة لتوفير مساحة السيرفر
    for f in [video_path, audio_path, srt_path, output_video]:
        if os.path.exists(f): os.remove(f)
    await status.delete()

def format_time(seconds):
    from datetime import timedelta
    td = str(timedelta(seconds=seconds)).replace('.', ',')
    return td if ',' in td else td + ",000"

if __name__ == "__main__":
    # تشغيل سيرفر الويب في الخلفية لمنع Render من إيقاف البوت
    Thread(target=run_flask).start()
    print("Bot is Starting...")
    bot.run()
