import json
import random
from aiogram import Bot, Dispatcher, executor, types

# ضع توكن البوت هنا بعد تغييره
TOKEN = "8594435310:AAGME5xtDacLIHraZvglEDceKkLcN1LIPTw"

bot = Bot(token=TOKEN)
dp = Dispatcher(bot)

DATA_FILE = "player_data.json"

# ====== تخزين البيانات ======
def load_data():
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# ====== نصائح واستراتيجيات ======
STRATEGY_TEMPLATES = {
    "attack": [
        "هاجم الخصم الأضعف أولاً ولا تتشتت.",
        "ادخل الهجوم فقط عندما تكون مهاراتك جاهزة.",
        "استهدف اللاعب الذي بعيد عن فريقه."
    ],
    "defense": [
        "ابقَ قريبًا من التغطية ولا تتقدم لوحدك.",
        "ركز على حماية النقطة وليس عدد القتلات.",
        "انتظر فريقك قبل الدفاع الجماعي."
    ],
    "objective": [
        "السيطرة على الهدف أهم من القتال الجانبي.",
        "ضع لاعب للمراقبة الخلفية دائمًا.",
        "سيطر على الزوايا الضيقة لتقليل الضرر."
    ]
}

def generate_advice(text):
    text = text.lower()
    adv = []

    if any(x in text for x in ["هجوم", "push", "attack"]):
        adv += STRATEGY_TEMPLATES["attack"]

    if any(x in text for x in ["دفاع", "defend"]):
        adv += STRATEGY_TEMPLATES["defense"]

    if any(x in text for x in ["هدف", "نقطة", "objective"]):
        adv += STRATEGY_TEMPLATES["objective"]

    adv.append("تواصل مع الفريق بكلمات قصيرة وواضحة.")
    random.shuffle(adv)
    return adv[:3]

# =========== أوامر البوت ===========
@dp.message_handler(commands=['start'])
async def start(msg: types.Message):
    await msg.answer(
        "👋 مرحباً! أنا بوت يساعدك في لعبة Minies.\n"
        "الأوامر المتاحة:\n"
        "/advise — نصائح استراتيجية\n"
        "/log — تسجيل نتيجة\n"
        "/stats — عرض الإحصاءات\n"
        "/training — تدريب يومي"
    )

@dp.message_handler(commands=['advise'])
async def advise(msg: types.Message):
    text = msg.get_args()
    if not text:
        await msg.answer("❗ مثال:\n/advise نحن نهاجم النقطة والفريق الخصم متمركز")
        return

    advices = generate_advice(text)
    response = "🧠 **أفضل خطة الآن:**\n"
    for i, a in enumerate(advices, 1):
        response += f"{i}. {a}\n"
    await msg.answer(response)

@dp.message_handler(commands=['log'])
async def log_game(msg: types.Message):
    args = msg.get_args().split()
    if len(args) < 2:
        await msg.answer("❗ مثال:\n/log win 25")
        return

    result, points = args[0], int(args[1])
    data = load_data()
    uid = str(msg.from_user.id)

    entry = {"result": result, "points": points}
    data.setdefault(uid, []).append(entry)
    save_data(data)

    await msg.answer("✅ تم تسجيل المباراة!")

@dp.message_handler(commands=['stats'])
async def stats(msg: types.Message):
    data = load_data()
    uid = str(msg.from_user.id)

    if uid not in data or len(data[uid]) == 0:
        await msg.answer("لا توجد سجلات بعد.")
        return

    total = len(data[uid])
    wins = sum(1 for e in data[uid] if e["result"] == "win")
    losses = total - wins
    points = sum(e["points"] for e in data[uid])

    await msg.answer(
        f"📊 **إحصاءاتك:**\n"
        f"المباريات: {total}\n"
        f"الانتصارات: {wins}\n"
        f"الخسائر: {losses}\n"
        f"إجمالي النقاط: {points}"
    )

@dp.message_handler(commands=['training'])
async def training(msg: types.Message):
    drills = [
        "🎯 تمرين: 10 دقائق تصويب على أهداف متحركة.",
        "⚡ تمرين: الدخول والخروج من المواجهة في ثانيتين.",
        "🧠 تمرين: شاهد مباراة احترافية دقيقة واحدة وسجل خطأ واحد فقط."
    ]
    await msg.answer(random.choice(drills))

if __name__ == "__main__":
    executor.start_polling(dp)
