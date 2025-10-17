import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv
from db import init_db, SessionLocal
from models import UserPrefs
from filters import SearchFilters

load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

def main_menu():
    kb = [
        [KeyboardButton(text="הגדרת עיר"), KeyboardButton(text="כתובת (מכיל)")],
        [KeyboardButton(text="טווח מחיר"), KeyboardButton(text="טווח חדרים")],
        [KeyboardButton(text="תיווך")],
        [KeyboardButton(text="בדיקת חיפוש עכשיו")],
    ]
    return ReplyKeyboardMarkup(keyboard=kb, resize_keyboard=True)

@dp.message(CommandStart())
async def start(m: Message):
    init_db()
    db = SessionLocal()
    if not db.get(UserPrefs, m.from_user.id):
        db.add(UserPrefs(user_id=m.from_user.id, brokerage="any"))
        db.commit()
    db.close()
    await m.answer("ברוך הבא לבוט חיפוש דירות! קבע/י פילטרים ושלח/י 'בדיקת חיפוש עכשיו'.", reply_markup=main_menu())

@dp.message(F.text == "הגדרת עיר")
async def set_city(m: Message):
    await m.answer("כתוב/כתבי את שם העיר…")

@dp.message(F.text == "כתובת (מכיל)")
async def set_addr(m: Message):
    await m.answer("כתוב/כתבי טקסט שצריך שיופיע בכתובת (למשל רחוב/אזור).")

@dp.message(F.text == "טווח מחיר")
async def set_price(m: Message):
    await m.answer("שלח/י בפורמט: מחיר_מינ-מחיר_מקס (למשל 4500-7000)")

@dp.message(F.text == "טווח חדרים")
async def set_rooms(m: Message):
    await m.answer("שלח/י בפורמט: חדרים_מינ-חדרים_מקס (למשל 2-4)")

@dp.message(F.text == "תיווך")
async def brokerage_menu(m: Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="בלי תיווך"), KeyboardButton(text="עם תיווך")],[KeyboardButton(text="לא משנה")]],
        resize_keyboard=True
    )
    await m.answer("בחר/י העדפה:", reply_markup=kb)

# קלט חופשי: אם אין עיר – נגדיר עיר; אחרת נעדכן address_contains
@dp.message(F.text.regexp(r"^(?!הגדרת עיר|כתובת \(מכיל\)|טווח מחיר|טווח חדרים|תיווך|בדיקת חיפוש עכשיו).+$"))
async def free_text(m: Message):
    txt = m.text.strip()
    db = SessionLocal()
    prefs = db.get(UserPrefs, m.from_user.id)
    if prefs is None:
        prefs = UserPrefs(user_id=m.from_user.id, brokerage="any")
        db.add(prefs)
    if not prefs.city:
        prefs.city = txt
        msg = f"מעולה, עיר נקבעה: {txt}"
    else:
        prefs.address_contains = txt
        msg = f"עודכן 'כתובת (מכיל)': {txt}"
    db.commit(); db.close()
    await m.answer(msg)

@dp.message(F.text.regexp(r"^\d+\s*-\s*\d+$"))
async def got_price_range(m: Message):
    lo, hi = [int(x) for x in m.text.replace(" ", "").split("-")]
    db = SessionLocal()
    prefs = db.get(UserPrefs, m.from_user.id) or UserPrefs(user_id=m.from_user.id, brokerage="any")
    prefs.price_min, prefs.price_max = lo, hi
    db.add(prefs); db.commit(); db.close()
    await m.answer(f"טווח מחיר עודכן: {lo}–{hi} ₪")

@dp.message(F.text.regexp(r"^\d+(\.\d+)?\s*-\s*\d+(\.\d+)?$"))
async def got_rooms_range(m: Message):
    lo, hi = [float(x) for x in m.text.replace(" ", "").split("-")]
    db = SessionLocal()
    prefs = db.get(UserPrefs, m.from_user.id) or UserPrefs(user_id=m.from_user.id, brokerage="any")
    prefs.rooms_min, prefs.rooms_max = lo, hi
    db.add(prefs); db.commit(); db.close()
    await m.answer(f"טווח חדרים עודכן: {lo}–{hi}")

@dp.message(F.text.in_({"בלי תיווך","עם תיווך","לא משנה"}))
async def set_brokerage(m: Message):
    map_val = {"בלי תיווך":"without","עם תיווך":"with","לא משנה":"any"}[m.text]
    db = SessionLocal()
    prefs = db.get(UserPrefs, m.from_user.id) or UserPrefs(user_id=m.from_user.id)
    prefs.brokerage = map_val
    db.add(prefs); db.commit(); db.close()
    await m.answer(f"הוגדר: {m.text}", reply_markup=main_menu())

@dp.message(F.text == "בדיקת חיפוש עכשיו")
async def manual_search(m: Message):
    await m.answer("מחפש עבורך… רגע.")
    from scrapers.yad2 import Yad2Scraper
    from utils import keep_new_listings, mark_sent
    db = SessionLocal()
    prefs = db.get(UserPrefs, m.from_user.id)
    f = SearchFilters(
        city=prefs.city, address_contains=prefs.address_contains,
        price_min=prefs.price_min, price_max=prefs.price_max,
        rooms_min=prefs.rooms_min, rooms_max=prefs.rooms_max,
        brokerage=prefs.brokerage or "any"
    )
    scraper = Yad2Scraper()
    items = await scraper.search(f)
    new = keep_new_listings(db, items)

    sent = 0
    for l in new[:10]:
        text = (f"🏷️ {l.title or 'מודעה'}\n"
                f"📍 {l.city or ''} {l.address or ''}\n"
                f"💰 {l.price or 'לא צוין'} ₪ | 🛏 {l.rooms or '?'} חדרים\n"
                f"🔗 {l.url}")
        await m.answer(text)
        mark_sent(db, m.from_user.id, l)
        sent += 1
    db.close()
    if sent == 0:
        await m.answer("לא נמצאו מודעות חדשות לפי הפילטרים שלך.")

if __name__ == "__main__":
    import asyncio, logging
    logging.basicConfig(level=logging.INFO)
    async def run():
        await dp.start_polling(bot)
    asyncio.run(run())
