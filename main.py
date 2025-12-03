# reminder_bot.py
import asyncio
import logging
import os
import signal
from datetime import datetime, date, time as dtime

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

# ---------- CONFIG ----------
API_TOKEN = os.getenv("8517091775:AAHOo8ZudoDFs9NrJoBf47yMpsNXDrnSLEg") or "8517091775:AAHOo8ZudoDFs9NrJoBf47yMpsNXDrnSLEg"
GROUP_USERNAME = "@starbit_chat"
CHANNEL_USERNAME = "@starbit_dev"

# ---------- LOGGING ----------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---------- LANG DATA ----------
lang_data = {
    "uz": {  # Kiril
        "greet": "🌟 Салом! Тилни танланг:",
        "main_menu": "📌 Асосий меню:",
        "add_timer": "➕ Таймер қўшиш",
        "view_delete_timer": "🗑️ Таймерларни кўриш / ўчириш",
        "change_lang": "🌍 Тилни ўзгартириш",
        "set_type": "📌 Эслатма турини танланг:",
        "set_time": "⏰ Эслатма вақтни киритинг (HH:MM):",
        "choose_day": "📅 Бугун ёки келажак сана?",
        "set_date": "📅 Санани киритинг (YYYY-MM-DD):",
        "set_text": "📝 Эслатма матнини киритинг:",
        "reminder_set": "✅ Эслатма муваффақиятли ўрнатилди!",
        "error_time": "❌ Илтимос HH:MM форматда киритинг. Масалан: 14:30",
        "error_date": "❌ Илтимос YYYY-MM-DD форматда киритинг. Масалан: 2025-12-05",
        "time_passed": "❌ Эслатма вақти ўтиб кетган! Илтимос келажак вақт киритинг.",
        "reminder_msg": "⏰ Эслатма!\n{text}",
        "reminder_deleted": "✅ Эслатма ўчирилди!",
        "no_reminders": "📭 Сизда эслатмалар мавжуд эмас!",
        "cancel": "❌ Бекор қилиш",
        "private": "Шахсий",
        "group": "Гуруҳ",
        "channel": "Канал",
        "today": "Бугун ✅",
        "future": "Келажак 📅",
    },
    "oz": {  # Lotin
        "greet": "🌟 Salom! Tilni tanlang:",
        "main_menu": "📌 Asosiy menyu:",
        "add_timer": "➕ Taymer qoʻshish",
        "view_delete_timer": "🗑️ Taymerlarni koʻrish / oʻchirish",
        "change_lang": "🌍 Tilni oʻzgartirish",
        "set_type": "📌 Eslatma turini tanlang:",
        "set_time": "⏰ Eslatma vaqtini kiriting (HH:MM):",
        "choose_day": "📅 Bugun yoki kelajak sana?",
        "set_date": "📅 Sanani kiriting (YYYY-MM-DD):",
        "set_text": "📝 Eslatma matnini kiriting:",
        "reminder_set": "✅ Eslatma muvaffaqiyatli oʻrnatildi!",
        "error_time": "❌ HH:MM formatda kiriting. Masalan: 14:30",
        "error_date": "❌ YYYY-MM-DD formatda kiriting. Masalan: 2025-12-05",
        "time_passed": "❌ Eslatma vaqti oʻtib ketgan! Kelajak vaqt kiriting.",
        "reminder_msg": "⏰ Eslatma!\n{text}",
        "reminder_deleted": "✅ Eslatma oʻchirildi!",
        "no_reminders": "📭 Eslatmalar mavjud emas!",
        "cancel": "❌ Bekor qilish",
        "private": "Shaxsiy",
        "group": "Guruh",
        "channel": "Kanal",
        "today": "Bugun ✅",
        "future": "Kelajak 📅",
    },
    "ru": {  # Rus
        "greet": "🌟 Привет! Выберите язык:",
        "main_menu": "📌 Главное меню:",
        "add_timer": "➕ Добавить таймер",
        "view_delete_timer": "🗑️ Просмотр / удаление таймеров",
        "change_lang": "🌍 Сменить язык",
        "set_type": "📌 Выберите тип напоминания:",
        "set_time": "⏰ Введите время (HH:MM):",
        "choose_day": "📅 Сегодня или будущая дата?",
        "set_date": "📅 Введите дату (YYYY-MM-DD):",
        "set_text": "📝 Введите текст:",
        "reminder_set": "✅ Напоминание установлено!",
        "error_time": "❌ Формат HH:MM. Например: 14:30",
        "error_date": "❌ Формат YYYY-MM-DD. Например: 2025-12-05",
        "time_passed": "❌ Время прошло! Введите будущее время.",
        "reminder_msg": "⏰ Напоминание!\n{text}",
        "reminder_deleted": "✅ Удалено!",
        "no_reminders": "📭 Нет напоминаний.",
        "cancel": "❌ Отмена",
        "private": "Личное",
        "group": "Группа",
        "channel": "Канал",
        "today": "Сегодня ✅",
        "future": "Будущее 📅",
    },
    "en": {  # Ingliz
        "greet": "🌟 Hello! Choose language:",
        "main_menu": "📌 Main menu:",
        "add_timer": "➕ Add Timer",
        "view_delete_timer": "🗑️ View / Delete Timers",
        "change_lang": "🌍 Change Language",
        "set_type": "📌 Choose reminder type:",
        "set_time": "⏰ Enter time (HH:MM):",
        "choose_day": "📅 Today or future date?",
        "set_date": "📅 Enter date (YYYY-MM-DD):",
        "set_text": "📝 Enter text:",
        "reminder_set": "✅ Reminder set!",
        "error_time": "❌ Format HH:MM. Example: 14:30",
        "error_date": "❌ Format YYYY-MM-DD",
        "time_passed": "❌ Time passed. Choose future.",
        "reminder_msg": "⏰ Reminder!\n{text}",
        "reminder_deleted": "✅ Deleted!",
        "no_reminders": "📭 No reminders.",
        "cancel": "❌ Cancel",
        "private": "Private",
        "group": "Group",
        "channel": "Channel",
        "today": "Today ✅",
        "future": "Future 📅",
    },
}

# ---------- STATES ----------
class ReminderStates(StatesGroup):
    choosing_type = State()
    choosing_day = State()
    entering_date = State()
    entering_time = State()
    entering_text = State()
    viewing = State()

# ---------- GLOBAL STORAGE ----------
user_lang: dict[int, str] = {}
tasks: dict[int, list] = {}
next_task_id: dict[int, int] = {}
reminder_tasks: dict[int, dict[int, asyncio.Task]] = {}

def get_lang(user_id: int) -> str:
    return user_lang.get(user_id, "uz")

def generate_task_id(user_id: int) -> int:
    nid = next_task_id.get(user_id, 1)
    next_task_id[user_id] = nid + 1
    return nid

async def schedule_reminder(bot: Bot, user_id: int, r_type: str, text: str, r_date: date, r_time: dtime):
    """
    Bu funktsiya reminder vaqtigacha kutadi va keyin yuboradi.
    Cancel qilinsa asyncio.CancelledError tushadi va funksiyani tugatadi.
    """
    now = datetime.now()
    remind_dt = datetime.combine(r_date, r_time)
    if remind_dt <= now:
        return
    wait_seconds = (remind_dt - now).total_seconds()
    try:
        # Wait non-blocking
        await asyncio.sleep(wait_seconds)
        msg = lang_data[get_lang(user_id)]["reminder_msg"].format(text=text)
        if r_type == "private":
            await bot.send_message(user_id, msg)
        elif r_type == "group":
            # group yoki channel mavjud bo'lmasa xato chiqmasligi uchun try/except
            try:
                await bot.send_message(GROUP_USERNAME, msg)
            except Exception:
                await bot.send_message(user_id, f"⚠️ Guruhga yuborishda xatolik. {msg}")
        elif r_type == "channel":
            try:
                await bot.send_message(CHANNEL_USERNAME, msg)
            except Exception:
                await bot.send_message(user_id, f"⚠️ Kanalga yuborishda xatolik. {msg}")
    except asyncio.CancelledError:
        # bekor qilingan bo'lsa, tinchlik bilan tugatamiz
        return
    except Exception as e:
        logger.exception("Reminder yuborishda xatolik: %s", e)

# ---------- BOT ----------
bot = Bot(API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ---------- HELPERS ----------
async def clean_and_edit(callback: CallbackQuery | None, text: str, markup=None):
    """
    Callback mavjud bo'lsa edit qilishga urinadi, bo'lmasa yangi xabar yuboradi.
    """
    if isinstance(callback, CallbackQuery):
        try:
            await callback.message.edit_reply_markup(reply_markup=None)
        except Exception:
            pass
        try:
            await callback.message.edit_text(text, reply_markup=markup)
            return
        except Exception:
            # edit qila olmasa, new message yubor
            try:
                await callback.message.answer(text, reply_markup=markup)
                return
            except Exception:
                pass
    # fallback: bot orqali umumiy xabar (agar callback yo'q bo'lsa)
    try:
        # Bu holat kam ishlatiladi; manager chaqiruvlarida ishlash uchun:
        await bot.send_message(callback.from_user.id if callback else 0, text, reply_markup=markup)
    except Exception:
        pass

async def main_menu(user_id: int):
    lang = get_lang(user_id)
    kb = InlineKeyboardBuilder()
    kb.button(text=lang_data[lang]["add_timer"], callback_data="menu_add")
    kb.button(text=lang_data[lang]["view_delete_timer"], callback_data="menu_view")
    kb.button(text=lang_data[lang]["change_lang"], callback_data="menu_lang")
    kb.adjust(1)
    await bot.send_message(user_id, lang_data[lang]["main_menu"], reply_markup=kb.as_markup())

async def edit_main_menu_callback(callback: CallbackQuery):
    lang = get_lang(callback.from_user.id)
    kb = InlineKeyboardBuilder()
    kb.button(text=lang_data[lang]["add_timer"], callback_data="menu_add")
    kb.button(text=lang_data[lang]["view_delete_timer"], callback_data="menu_view")
    kb.button(text=lang_data[lang]["change_lang"], callback_data="menu_lang")
    kb.adjust(1)
    await clean_and_edit(callback, lang_data[lang]["main_menu"], kb.as_markup())

# ---------- HANDLERS ----------
@dp.message(Command("start"))
async def start_handler(message: Message, state: FSMContext):
    kb = InlineKeyboardBuilder()
    kb.button(text="🇺🇿 O’z", callback_data="lang_oz")
    kb.button(text="🇺🇿 Ўз", callback_data="lang_uz")
    kb.button(text="🇷🇺 Ru", callback_data="lang_ru")
    kb.button(text="🇬🇧 En", callback_data="lang_en")
    kb.adjust(2)
    await message.answer("🌍 Tilni tanlang / Choose language:", reply_markup=kb.as_markup())
    await state.clear()

@dp.callback_query(F.data.startswith("lang_"))
async def lang_selected(call: CallbackQuery):
    lang = call.data.split("_")[1]
    user_lang[call.from_user.id] = lang
    try:
        await call.message.edit_text(lang_data[lang]["greet"])
    except Exception:
        await call.message.answer(lang_data[lang]["greet"])
    await edit_main_menu_callback(call)
    await call.answer()

@dp.callback_query(F.data == "menu_lang")
async def menu_lang(call: CallbackQuery):
    kb = InlineKeyboardBuilder()
    kb.button(text="🇺🇿 O’z", callback_data="lang_oz")
    kb.button(text="🇺🇿 Ўз", callback_data="lang_uz")
    kb.button(text="🇷🇺 Ru", callback_data="lang_ru")
    kb.button(text="🇬🇧 En", callback_data="lang_en")
    kb.adjust(2)
    await clean_and_edit(call, "🌍 Tilni tanlang / Choose language:", kb.as_markup())
    await call.answer()

# ---------- MENU ADD / VIEW ----------
@dp.callback_query(F.data == "menu_add")
async def menu_add(call: CallbackQuery, state: FSMContext):
    lang = get_lang(call.from_user.id)
    kb = InlineKeyboardBuilder()
    kb.button(text=lang_data[lang]["private"], callback_data="type_private")
    kb.button(text=lang_data[lang]["group"], callback_data="type_group")
    kb.button(text=lang_data[lang]["channel"], callback_data="type_channel")
    kb.adjust(1)
    await clean_and_edit(call, lang_data[lang]["set_type"], kb.as_markup())
    await state.set_state(ReminderStates.choosing_type)
    await call.answer()

@dp.callback_query(F.data == "menu_view")
async def menu_view(call: CallbackQuery, state: FSMContext):
    lang = get_lang(call.from_user.id)
    user_tasks = tasks.get(call.from_user.id, [])
    if not user_tasks:
        await clean_and_edit(call, lang_data[lang]["no_reminders"])
        await edit_main_menu_callback(call)
        await call.answer()
        return
    kb = InlineKeyboardBuilder()
    # ko'rsatish uchun ixcham matn yarating
    for t in user_tasks:
        txt = f"{t['text']} — {t['date']} {t['time'].strftime('%H:%M')}"
        kb.button(text=txt, callback_data=f"delete_{t['id']}")
    kb.button(text=lang_data[lang]["cancel"], callback_data="cancel")
    kb.adjust(1)
    await clean_and_edit(call, lang_data[lang]["view_delete_timer"], kb.as_markup())
    await state.set_state(ReminderStates.viewing)
    await call.answer()

# ---------- CHOOSING TYPE / TIME / DAY / DATE / TEXT ----------
@dp.callback_query(F.data.startswith("type_"), StateFilter(ReminderStates.choosing_type))
async def choose_type(call: CallbackQuery, state: FSMContext):
    chosen = call.data.split("_")[1]
    await state.update_data(reminder_type=chosen)
    lang = get_lang(call.from_user.id)
    # so'rov vaqt kiritish uchun
    await clean_and_edit(call, lang_data[lang]["set_time"], None)
    await state.set_state(ReminderStates.entering_time)
    await call.answer()

@dp.message(StateFilter(ReminderStates.entering_time))
async def enter_time(message: Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    text = message.text.strip()
    try:
        entered_time = datetime.strptime(text, "%H:%M").time()
    except Exception:
        await message.answer(lang_data[lang]["error_time"])
        return
    now = datetime.now()
    if datetime.combine(now.date(), entered_time) <= now:
        await message.answer(lang_data[lang]["time_passed"])
        return
    await state.update_data(reminder_time=entered_time)
    kb = InlineKeyboardBuilder()
    kb.button(text=lang_data[lang]["today"], callback_data="day_today")
    kb.button(text=lang_data[lang]["future"], callback_data="day_future")
    kb.adjust(2)
    await message.answer(lang_data[lang]["choose_day"], reply_markup=kb.as_markup())
    await state.set_state(ReminderStates.choosing_day)

# ---------- DAY / DATE HANDLERS ----------
@dp.callback_query(F.data == "day_today", StateFilter(ReminderStates.choosing_day))
async def choose_day_today(call: CallbackQuery, state: FSMContext):
    now = datetime.now()
    data = await state.get_data()
    r_time: dtime = data.get("reminder_time")
    if not r_time:
        await call.answer("❌ Vaqt topilmadi. Qayta boshlang.")
        return
    if datetime.combine(now.date(), r_time) <= now:
        lang = get_lang(call.from_user.id)
        await clean_and_edit(call, lang_data[lang]["time_passed"])
        await call.answer()
        return
    await state.update_data(reminder_date=now.date())
    lang = get_lang(call.from_user.id)
    await clean_and_edit(call, lang_data[lang]["set_text"], None)
    await state.set_state(ReminderStates.entering_text)
    await call.answer()

@dp.callback_query(F.data == "day_future", StateFilter(ReminderStates.choosing_day))
async def choose_day_future(call: CallbackQuery, state: FSMContext):
    lang = get_lang(call.from_user.id)
    await clean_and_edit(call, lang_data[lang]["set_date"], None)
    await state.set_state(ReminderStates.entering_date)
    await call.answer()

@dp.message(StateFilter(ReminderStates.entering_date))
async def enter_date(message: Message, state: FSMContext):
    lang = get_lang(message.from_user.id)
    text = message.text.strip()
    try:
        entered_date = datetime.strptime(text, "%Y-%m-%d").date()
    except Exception:
        await message.answer(lang_data[lang]["error_date"])
        return
    data = await state.get_data()
    r_time: dtime = data.get("reminder_time")
    if not r_time:
        await message.answer("❌ Iltimos qayta boshlang va vaqtni kiriting.")
        return
    if datetime.combine(entered_date, r_time) <= datetime.now():
        await message.answer(lang_data[lang]["time_passed"])
        return
    await state.update_data(reminder_date=entered_date)
    await message.answer(lang_data[lang]["set_text"])
    await state.set_state(ReminderStates.entering_text)

# ---------- ENTER TEXT / SAVE REMINDER ----------
@dp.message(StateFilter(ReminderStates.entering_text))
async def enter_text(message: Message, state: FSMContext):
    user_id = message.from_user.id
    lang = get_lang(user_id)
    data = await state.get_data()
    task_id = generate_task_id(user_id)
    r_type = data.get("reminder_type", "private")
    r_date = data.get("reminder_date", datetime.now().date())
    r_time = data.get("reminder_time", datetime.now().time())
    r_text = message.text.strip()
    # saqlash
    task_info = {"id": task_id, "type": r_type, "date": r_date, "time": r_time, "text": r_text}
    tasks.setdefault(user_id, []).append(task_info)
    # background task yaratish
    bg_task = asyncio.create_task(schedule_reminder(bot, user_id, r_type, r_text, r_date, r_time))
    reminder_tasks.setdefault(user_id, {})[task_id] = bg_task
    await message.answer(lang_data[lang]["reminder_set"])
    await state.clear()
    await main_menu(user_id)

# ---------- DELETE / CANCEL ----------
@dp.callback_query(StateFilter(ReminderStates.viewing), F.data.startswith("delete_"))
async def delete_timer(call: CallbackQuery, state: FSMContext):
    user_id = call.from_user.id
    lang = get_lang(user_id)
    try:
        chosen_id = int(call.data.split("_")[1])
    except Exception:
        await clean_and_edit(call, "❌ Noto'g'ri id")
        await call.answer()
        return
    user_tasks = tasks.get(user_id, [])
    selected = None
    for t in user_tasks:
        if t["id"] == chosen_id:
            selected = t
            break
    if not selected:
        await clean_and_edit(call, "❌ Eslatma topilmadi!")
        await call.answer()
        return
    # ro'yxatdan o'chirish
    tasks[user_id] = [t for t in user_tasks if t["id"] != chosen_id]
    # background taskni bekor qilish
    try:
        old = reminder_tasks.get(user_id, {}).pop(chosen_id, None)
        if old:
            old.cancel()
    except Exception:
        logger.exception("Cancel error")
    await clean_and_edit(call, lang_data[lang]["reminder_deleted"])
    await asyncio.sleep(0.25)
    await edit_main_menu_callback(call)
    await state.clear()
    await call.answer()

@dp.callback_query(StateFilter(ReminderStates.viewing), F.data == "cancel")
async def cancel_view(call: CallbackQuery, state: FSMContext):
    await edit_main_menu_callback(call)
    await state.clear()
    await call.answer()

# ---------- Graceful shutdown: canceling background tasks ----------
async def shutdown():
    logger.info("Shutdown: background tasks cancel qilinmoqda...")
    # barcha reminder taskslarni bekor qilamiz
    for u_id, m in list(reminder_tasks.items()):
        for t_id, t in list(m.items()):
            try:
                t.cancel()
            except Exception:
                pass
    await bot.session.close()
    logger.info("Bot sessiyasi yopildi.")

def _signal_handler(loop, signame):
    logger.info("Received signal %s. Start shutdown...", signame)
    for task in asyncio.all_tasks(loop):
        task.cancel()

# ---------- RUN ----------
if __name__ == "__main__":
    logging.info("Bot ishlayapti...")
    # signal handler (Unix/Windows mosligi uchun minimal)
    try:
        loop = asyncio.get_event_loop()
        for s in ("SIGINT", "SIGTERM"):
            try:
                loop.add_signal_handler(getattr(signal, s), lambda s=s: _signal_handler(loop, s))
            except Exception:
                pass
    except Exception:
        pass

    try:
        dp.run_polling(bot)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Stopping...")
    finally:
        # Zavodiy tozalash
        try:
            loop.run_until_complete(shutdown())
        except Exception:
            pass
        logger.info("Bot to'xtadi.")
