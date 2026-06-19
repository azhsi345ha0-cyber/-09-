import os
import logging
import requests
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)

# ─── تنظیمات ───────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
OPENWEATHER_API = os.getenv("OPENWEATHER_API", "YOUR_OPENWEATHER_KEY")
EXCHANGERATE_API = os.getenv("EXCHANGERATE_API", "YOUR_EXCHANGERATE_KEY")
CLAUDE_API = os.getenv("CLAUDE_API", "YOUR_ANTHROPIC_KEY")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ─── حالت‌های مکالمه ────────────────────────────────────────
(LANG, MENU, WEATHER_CITY, CURRENCY_AMOUNT, MATH_PROBLEM,
 CALORIES_FOOD, SPORT_GOAL, QUIZ_ANSWER, SUMMARY_TEXT,
 LANGUAGE_LEARN, JOKE_CATEGORY) = range(11)

# ─── متون چندزبانه ─────────────────────────────────────────
TEXTS = {
    "fa": {
        "welcome": "سلام! 👋\nبه ربات چندمنظوره خوش اومدی!\nزبان خودت رو انتخاب کن:",
        "menu": "📋 منوی اصلی\nیه گزینه انتخاب کن:",
        "weather": "🌤 آب‌وهوا",
        "currency": "💱 تبدیل ارز و طلا",
        "math": "➕ حل مسئله ریاضی",
        "calories": "🥗 کالری‌شمار",
        "sport": "💪 برنامه ورزشی",
        "quiz": "🎯 کوییز و بازی",
        "summary": "📝 خلاصه‌ساز متن",
        "language": "🗣 آموزش زبان",
        "joke": "😂 جوک و سرگرمی",
        "back": "🔙 برگشت",
        "enter_city": "نام شهر رو به انگلیسی بنویس (مثال: Tehran):",
        "enter_amount": "مقدار و ارز مبدا و مقصد بنویس\nمثال: 100 USD به IRR",
        "enter_math": "مسئله ریاضیت رو بنویس:",
        "enter_food": "نام غذا یا ماده غذایی رو بنویس:",
        "enter_sport_goal": "هدفت چیه؟\nمثال: کاهش وزن، عضله‌سازی، استقامت",
        "enter_summary": "متنی که می‌خوای خلاصه بشه رو بفرست:",
        "choose_lang": "کدوم زبان یاد می‌گیری؟",
        "choose_joke": "نوع جوک رو انتخاب کن:",
        "error": "❌ خطایی رخ داد. دوباره امتحان کن.",
        "processing": "⏳ در حال پردازش...",
    },
    "en": {
        "welcome": "Hello! 👋\nWelcome to the Multi-Purpose Bot!\nChoose your language:",
        "menu": "📋 Main Menu\nChoose an option:",
        "weather": "🌤 Weather",
        "currency": "💱 Currency & Gold",
        "math": "➕ Math Solver",
        "calories": "🥗 Calorie Counter",
        "sport": "💪 Workout Plan",
        "quiz": "🎯 Quiz & Games",
        "summary": "📝 Text Summarizer",
        "language": "🗣 Language Learning",
        "joke": "😂 Jokes",
        "back": "🔙 Back",
        "enter_city": "Enter city name (e.g.: London):",
        "enter_amount": "Enter amount and currencies\nExample: 100 USD to EUR",
        "enter_math": "Enter your math problem:",
        "enter_food": "Enter food name:",
        "enter_sport_goal": "What's your goal?\nExample: weight loss, muscle gain, endurance",
        "enter_summary": "Send the text you want summarized:",
        "choose_lang": "Which language are you learning?",
        "choose_joke": "Choose joke category:",
        "error": "❌ An error occurred. Please try again.",
        "processing": "⏳ Processing...",
    },
    "ar": {
        "welcome": "مرحباً! 👋\nأهلاً بك في البوت متعدد الأغراض!\nاختر لغتك:",
        "menu": "📋 القائمة الرئيسية\nاختر خياراً:",
        "weather": "🌤 الطقس",
        "currency": "💱 تحويل العملات",
        "math": "➕ حل المسائل",
        "calories": "🥗 حساب السعرات",
        "sport": "💪 برنامج رياضي",
        "quiz": "🎯 اختبارات وألعاب",
        "summary": "📝 تلخيص النصوص",
        "language": "🗣 تعلم اللغات",
        "joke": "😂 النكت والترفيه",
        "back": "🔙 رجوع",
        "enter_city": "أدخل اسم المدينة بالإنجليزية:",
        "enter_amount": "أدخل المبلغ والعملات\nمثال: 100 USD إلى EUR",
        "enter_math": "أدخل المسألة الرياضية:",
        "enter_food": "أدخل اسم الطعام:",
        "enter_sport_goal": "ما هو هدفك؟",
        "enter_summary": "أرسل النص المراد تلخيصه:",
        "choose_lang": "أي لغة تتعلم؟",
        "choose_joke": "اختر نوع النكتة:",
        "error": "❌ حدث خطأ. حاول مرة أخرى.",
        "processing": "⏳ جارٍ المعالجة...",
    },
    "tr": {
        "welcome": "Merhaba! 👋\nÇok Amaçlı Bot'a hoş geldiniz!\nDilinizi seçin:",
        "menu": "📋 Ana Menü\nBir seçenek seçin:",
        "weather": "🌤 Hava Durumu",
        "currency": "💱 Döviz & Altın",
        "math": "➕ Matematik Çözücü",
        "calories": "🥗 Kalori Sayacı",
        "sport": "💪 Spor Programı",
        "quiz": "🎯 Quiz & Oyunlar",
        "summary": "📝 Metin Özetleyici",
        "language": "🗣 Dil Öğrenme",
        "joke": "😂 Fıkralar",
        "back": "🔙 Geri",
        "enter_city": "Şehir adını İngilizce girin:",
        "enter_amount": "Miktar ve dövizleri girin\nÖrnek: 100 USD to TRY",
        "enter_math": "Matematik probleminizi girin:",
        "enter_food": "Yiyecek adını girin:",
        "enter_sport_goal": "Hedefiniz nedir?",
        "enter_summary": "Özetlenecek metni gönderin:",
        "choose_lang": "Hangi dili öğreniyorsunuz?",
        "choose_joke": "Fıkra kategorisi seçin:",
        "error": "❌ Bir hata oluştu. Tekrar deneyin.",
        "processing": "⏳ İşleniyor...",
    }
}

def get_lang(context):
    return context.user_data.get("lang", "fa")

def t(key, context):
    lang = get_lang(context)
    return TEXTS.get(lang, TEXTS["fa"]).get(key, key)

# ─── کلاید API (هوش مصنوعی) ────────────────────────────────
def ask_claude(prompt: str, system: str = "") -> str:
    try:
        headers = {
            "x-api-key": CLAUDE_API,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json"
        }
        body = {
            "model": "claude-haiku-4-5-20251001",
            "max_tokens": 1024,
            "system": system or "You are a helpful assistant. Answer concisely.",
            "messages": [{"role": "user", "content": prompt}]
        }
        r = requests.post("https://api.anthropic.com/v1/messages", json=body, headers=headers, timeout=30)
        data = r.json()
        return data["content"][0]["text"]
    except Exception as e:
        logger.error(f"Claude error: {e}")
        return "❌ خطا در پردازش"

# ─── آب‌وهوا ────────────────────────────────────────────────
def get_weather(city: str) -> str:
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={OPENWEATHER_API}&units=metric&lang=fa"
        r = requests.get(url, timeout=10).json()
        if r.get("cod") != 200:
            return "❌ شهر پیدا نشد."
        desc = r["weather"][0]["description"]
        temp = r["main"]["temp"]
        feels = r["main"]["feels_like"]
        humidity = r["main"]["humidity"]
        wind = r["wind"]["speed"]
        return (f"🌍 {r['name']}\n"
                f"🌡 دما: {temp}°C (احساس: {feels}°C)\n"
                f"☁️ وضع: {desc}\n"
                f"💧 رطوبت: {humidity}%\n"
                f"💨 باد: {wind} m/s")
    except:
        return "❌ خطا در دریافت آب‌وهوا"

# ─── تبدیل ارز ──────────────────────────────────────────────
def convert_currency(text: str) -> str:
    try:
        url = f"https://v6.exchangerate-api.com/v6/{EXCHANGERATE_API}/latest/USD"
        r = requests.get(url, timeout=10).json()
        rates = r.get("conversion_rates", {})
        parts = text.upper().replace(" به ", " TO ").replace(" به", " TO").split()
        amount = float(parts[0])
        from_cur = parts[1]
        to_cur = parts[3] if len(parts) > 3 else parts[-1]
        if from_cur not in rates or to_cur not in rates:
            return "❌ ارز پشتیبانی نمی‌شه. مثال: 100 USD به EUR"
        usd_amount = amount / rates[from_cur]
        result = usd_amount * rates[to_cur]
        return f"💱 {amount:,.2f} {from_cur} = {result:,.2f} {to_cur}"
    except:
        return "❌ فرمت اشتباه. مثال: 100 USD به EUR"

# ─── کیبوردها ───────────────────────────────────────────────
def lang_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇮🇷 فارسی", callback_data="lang_fa"),
         InlineKeyboardButton("🇬🇧 English", callback_data="lang_en")],
        [InlineKeyboardButton("🇦🇪 العربية", callback_data="lang_ar"),
         InlineKeyboardButton("🇹🇷 Türkçe", callback_data="lang_tr")],
    ])

def main_menu_keyboard(context):
    lang = get_lang(context)
    tx = TEXTS[lang]
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(tx["weather"], callback_data="weather"),
         InlineKeyboardButton(tx["currency"], callback_data="currency")],
        [InlineKeyboardButton(tx["math"], callback_data="math"),
         InlineKeyboardButton(tx["calories"], callback_data="calories")],
        [InlineKeyboardButton(tx["sport"], callback_data="sport"),
         InlineKeyboardButton(tx["quiz"], callback_data="quiz")],
        [InlineKeyboardButton(tx["summary"], callback_data="summary"),
         InlineKeyboardButton(tx["language"], callback_data="language")],
        [InlineKeyboardButton(tx["joke"], callback_data="joke")],
    ])

def back_keyboard(context):
    return InlineKeyboardMarkup([[InlineKeyboardButton(t("back", context), callback_data="menu")]])

# ─── هندلرها ────────────────────────────────────────────────
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        TEXTS["fa"]["welcome"],
        reply_markup=lang_keyboard()
    )
    return LANG

async def lang_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    lang = query.data.replace("lang_", "")
    context.user_data["lang"] = lang
    await query.edit_message_text(t("menu", context), reply_markup=main_menu_keyboard(context))
    return MENU

async def menu_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "menu":
        await query.edit_message_text(t("menu", context), reply_markup=main_menu_keyboard(context))
        return MENU

    elif data == "weather":
        await query.edit_message_text(t("enter_city", context), reply_markup=back_keyboard(context))
        return WEATHER_CITY

    elif data == "currency":
        await query.edit_message_text(t("enter_amount", context), reply_markup=back_keyboard(context))
        return CURRENCY_AMOUNT

    elif data == "math":
        await query.edit_message_text(t("enter_math", context), reply_markup=back_keyboard(context))
        return MATH_PROBLEM

    elif data == "calories":
        await query.edit_message_text(t("enter_food", context), reply_markup=back_keyboard(context))
        return CALORIES_FOOD

    elif data == "sport":
        await query.edit_message_text(t("enter_sport_goal", context), reply_markup=back_keyboard(context))
        return SPORT_GOAL

    elif data == "quiz":
        context.user_data["score"] = 0
        await send_quiz(query, context)
        return QUIZ_ANSWER

    elif data == "summary":
        await query.edit_message_text(t("enter_summary", context), reply_markup=back_keyboard(context))
        return SUMMARY_TEXT

    elif data == "language":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("🇬🇧 English", callback_data="learn_english"),
             InlineKeyboardButton("🇩🇪 Deutsch", callback_data="learn_german")],
            [InlineKeyboardButton("🇫🇷 Français", callback_data="learn_french"),
             InlineKeyboardButton("🇯🇵 日本語", callback_data="learn_japanese")],
            [InlineKeyboardButton(t("back", context), callback_data="menu")]
        ])
        await query.edit_message_text(t("choose_lang", context), reply_markup=kb)
        return LANGUAGE_LEARN

    elif data == "joke":
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("😄 عمومی", callback_data="joke_general"),
             InlineKeyboardButton("👨‍💻 برنامه‌نویسی", callback_data="joke_programming")],
            [InlineKeyboardButton("🐾 حیوانات", callback_data="joke_animals"),
             InlineKeyboardButton("🍕 غذا", callback_data="joke_food")],
            [InlineKeyboardButton(t("back", context), callback_data="menu")]
        ])
        await query.edit_message_text(t("choose_joke", context), reply_markup=kb)
        return JOKE_CATEGORY

    elif data.startswith("learn_"):
        lang_name = data.replace("learn_", "")
        lang_map = {"english": "انگلیسی", "german": "آلمانی", "french": "فرانسوی", "japanese": "ژاپنی"}
        user_lang = get_lang(context)
        prompt = f"Teach me 5 useful {lang_name} phrases with their {user_lang} translation. Format each as: Phrase - Translation - Pronunciation"
        msg = await query.edit_message_text(t("processing", context))
        result = ask_claude(prompt)
        await msg.edit_text(f"📚 {lang_map.get(lang_name, lang_name)}:\n\n{result}", reply_markup=back_keyboard(context))
        return MENU

    elif data.startswith("joke_"):
        category = data.replace("joke_", "")
        cat_map = {"general": "عمومی و روزمره", "programming": "برنامه‌نویسی", "animals": "حیوانات", "food": "غذا"}
        prompt = f"Tell me a funny joke in {'Persian' if get_lang(context)=='fa' else 'English'} about {category}. Make it clean and suitable for all ages."
        msg = await query.edit_message_text(t("processing", context))
        result = ask_claude(prompt)
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("😂 جوک دیگه", callback_data=data)],
            [InlineKeyboardButton(t("back", context), callback_data="menu")]
        ])
        await msg.edit_text(f"😂 {result}", reply_markup=kb)
        return JOKE_CATEGORY

    elif data.startswith("quiz_"):
        answer = data.replace("quiz_", "")
        correct = context.user_data.get("correct_answer", "")
        score = context.user_data.get("score", 0)
        if answer == correct:
            score += 1
            context.user_data["score"] = score
            result_text = f"✅ درست! امتیاز: {score}"
        else:
            result_text = f"❌ اشتباه! جواب درست: {correct}\nامتیاز: {score}"
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton("❓ سوال بعدی", callback_data="quiz")],
            [InlineKeyboardButton(t("back", context), callback_data="menu")]
        ])
        await query.edit_message_text(result_text, reply_markup=kb)
        return MENU

    return MENU

async def send_quiz(query, context):
    lang = get_lang(context)
    prompt = f"""Generate a multiple choice quiz question in {'Persian' if lang=='fa' else 'English'}.
Return ONLY this JSON format (no markdown):
{{"question":"...","options":["A) ...","B) ...","C) ...","D) ..."],"answer":"A"}}"""
    result = ask_claude(prompt)
    import json, re
    try:
        clean = re.sub(r'```json|```', '', result).strip()
        data = json.loads(clean)
        q = data["question"]
        opts = data["options"]
        correct = data["answer"]
        context.user_data["correct_answer"] = correct
        kb = InlineKeyboardMarkup([
            [InlineKeyboardButton(opts[0], callback_data=f"quiz_A"),
             InlineKeyboardButton(opts[1], callback_data=f"quiz_B")],
            [InlineKeyboardButton(opts[2], callback_data=f"quiz_C"),
             InlineKeyboardButton(opts[3], callback_data=f"quiz_D")],
            [InlineKeyboardButton(t("back", context), callback_data="menu")]
        ])
        score = context.user_data.get("score", 0)
        await query.edit_message_text(f"🎯 امتیاز: {score}\n\n❓ {q}", reply_markup=kb)
    except:
        await query.edit_message_text(t("error", context), reply_markup=back_keyboard(context))

# ─── هندلرهای متن ───────────────────────────────────────────
async def handle_weather(update: Update, context: ContextTypes.DEFAULT_TYPE):
    city = update.message.text.strip()
    msg = await update.message.reply_text(t("processing", context))
    result = get_weather(city)
    await msg.edit_text(result, reply_markup=back_keyboard(context))
    return MENU

async def handle_currency(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    result = convert_currency(text)
    await update.message.reply_text(result, reply_markup=back_keyboard(context))
    return MENU

async def handle_math(update: Update, context: ContextTypes.DEFAULT_TYPE):
    problem = update.message.text.strip()
    msg = await update.message.reply_text(t("processing", context))
    lang = get_lang(context)
    system = f"You are a math tutor. Solve the problem step by step in {'Persian' if lang=='fa' else 'English'}. Show all steps clearly."
    result = ask_claude(problem, system)
    await msg.edit_text(f"📐 {result}", reply_markup=back_keyboard(context))
    return MENU

async def handle_calories(update: Update, context: ContextTypes.DEFAULT_TYPE):
    food = update.message.text.strip()
    msg = await update.message.reply_text(t("processing", context))
    lang = get_lang(context)
    prompt = f"Provide calorie information for: {food}. Include calories per 100g, protein, carbs, fat. Answer in {'Persian' if lang=='fa' else 'English'}."
    result = ask_claude(prompt)
    await msg.edit_text(f"🥗 {result}", reply_markup=back_keyboard(context))
    return MENU

async def handle_sport(update: Update, context: ContextTypes.DEFAULT_TYPE):
    goal = update.message.text.strip()
    msg = await update.message.reply_text(t("processing", context))
    lang = get_lang(context)
    prompt = f"Create a simple weekly workout plan for goal: {goal}. Keep it practical and beginner-friendly. Answer in {'Persian' if lang=='fa' else 'English'}."
    result = ask_claude(prompt)
    await msg.edit_text(f"💪 {result}", reply_markup=back_keyboard(context))
    return MENU

async def handle_summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text.strip()
    if len(text) < 50:
        await update.message.reply_text("متن خیلی کوتاهه. لطفاً متن بیشتری بفرست.")
        return SUMMARY_TEXT
    msg = await update.message.reply_text(t("processing", context))
    lang = get_lang(context)
    prompt = f"Summarize the following text in 3-5 bullet points in {'Persian' if lang=='fa' else 'English'}:\n\n{text}"
    result = ask_claude(prompt)
    await msg.edit_text(f"📝 خلاصه:\n\n{result}", reply_markup=back_keyboard(context))
    return MENU

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("❌ لغو شد.", reply_markup=main_menu_keyboard(context))
    return MENU

# ─── اجرا ───────────────────────────────────────────────────
def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            LANG: [CallbackQueryHandler(lang_callback, pattern="^lang_")],
            MENU: [CallbackQueryHandler(menu_callback)],
            WEATHER_CITY: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_weather),
                CallbackQueryHandler(menu_callback, pattern="^menu$")
            ],
            CURRENCY_AMOUNT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_currency),
                CallbackQueryHandler(menu_callback, pattern="^menu$")
            ],
            MATH_PROBLEM: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_math),
                CallbackQueryHandler(menu_callback, pattern="^menu$")
            ],
            CALORIES_FOOD: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_calories),
                CallbackQueryHandler(menu_callback, pattern="^menu$")
            ],
            SPORT_GOAL: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_sport),
                CallbackQueryHandler(menu_callback, pattern="^menu$")
            ],
            QUIZ_ANSWER: [CallbackQueryHandler(menu_callback)],
            SUMMARY_TEXT: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_summary),
                CallbackQueryHandler(menu_callback, pattern="^menu$")
            ],
            LANGUAGE_LEARN: [CallbackQueryHandler(menu_callback)],
            JOKE_CATEGORY: [CallbackQueryHandler(menu_callback)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        per_user=True,
        per_chat=True,
    )

    app.add_handler(conv)
    app.add_handler(CommandHandler("start", start))

    print("✅ ربات شروع به کار کرد...")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
