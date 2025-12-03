# filename: reminder_bot.py
import asyncio
import json
import logging
import os
from datetime import datetime, date, time as dtime

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, CallbackQuery
from aiogram.filters import Command, StateFilter
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

# ---------- CONFIG ----------
# Tavsiya: real TOKENni environmentdan oling:
API_TOKEN = os.getenv("REMINDER_BOT_TOKEN", "YOUR_TOKEN_HERE")
GROUP_USERNAME = os.getenv("GROUP_USERNAME", "@starbit_chat")
CHANNEL_USERNAME = os.getenv("CHANNEL_USERNAME", "@starbit_dev")
DATA_FILE = "reminders.json"  # eslatmalarni shu faylda saqlaymiz

# ---------- LOGGING ----------
logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# ---------- LANG DATA ----------
lang_data = {
    "uz": {  # Kiril
        "greet": "🌟 Салом! Тилни танланг:",
        "main_menu": "📌 Асосий меню:",
        "add_timer": "➕ Таймер қўшиш",
        "view_delete_timer": "🗂️ Таймерларни кўриш / ўчириш",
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
        "list_header": "📝 Сизнинг эслатмаларингиз:"
    },
    "oz": {  # Lotin
        "greet": "🌟 Salom! Tilni tanlang:",
        "main_menu": "📌 Asosiy menyu:",
        "add_timer": "➕ Taymer qoʻshish",
        "view_delete_timer": "🗂️ Taymerlarni koʻrish / oʻchirish",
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
        "list_header": "📝 Sizning eslatmalaringiz:"
    },
    "ru": {
        "greet": "🌟 Привет! Выберите язык:",
        "main_menu": "📌 Главное меню:",
        "add_timer": "➕ Добавить таймер",
        "view_delete_timer": "🗂️ Просмотр / удаление напоминаний",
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
        "list_header": "📝 Ваши напоминания:"
    },
    "en": {
        "greet": "🌟 Hello! Choose language:",
        "main_menu": "📌 Main menu:",
        "add_timer": "➕ Add timer",
        "view_delete_timer": "🗂️ View / delete reminders",
        "change_lang": "🌍 Change language",
        "set_type": "📌 Choose reminder type:",
        "set_time": "⏰ Enter time (HH:MM):",
        "choose_day": "📅 Today or future date?",
        "set_date": "📅 Enter date (YYYY-MM-DD):",
        "set_text": "📝 Enter text:",
        "reminder_set": "✅ Reminder set!",
        "error_time": "❌ Format HH:MM. Example: 14:30",
        "error_date": "❌ Format YYYY-MM-DD. Example: 2025-12-05",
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
        "list_header": "📝 Your reminders:"
    }
}

# ---------- STATES ----------
class ReminderStates(StatesGroup):
    choosing_type = State()
    choosing_day = State()
    entering_date = State()
    entering_time = State()
    entering_text = State()
    viewing = State()

# ---------- IN-MEMORY STORAGE ----------
user_lang = {}          # user_id -> lang code
tasks = {}              # user_id -> list of task dicts
next_task_id = {}       # user_id -> next id int
reminder_tasks = {}     # user_id -> dict(task_id -> asyncio.Task)


# ---------- UTIL: persist to file ----------
def save_all_to_file():
    """Save tasks and next_task_id to DATA_FILE (JSON)."""
    try:
        serializable = {}
        for uid, tlist in tasks.items():
            serializable[str(uid)] = []
            for t in tlist:
                # convert date/time to iso strings
                serializable[str(uid)].append({
                    "id": t["id"],
                    "type": t["type"],
                    "date": t["date"].isoformat(),
                    "time": t["time"].strftime("%H:%M"),
                    "text": t["text"]
                })
        meta = {"tasks": serializable, "next_task_id": {str(k): v for k, v in next_task_id.items()},
                "user_lang": {str(k): v for k, v in user_lang.items()}}
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)
        logger.debug("Saved reminders to %s", DATA_FILE)
    except Exception as e:
        logger.exception("Failed to save reminders: %s", e)


def load_all_from_file():
    """Load tasks and next_task_id from DATA_FILE."""
    if not os.path.exists(DATA_FILE):
        return
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            meta = json.load(f)
        raw_tasks = meta.get("tasks", {})
        for uid_str, tlist in raw_tasks.items():
            uid = int(uid_str)
            tasks[uid] = []
            for t in tlist:
                tasks[uid].append({
                    "id": t["id"],
                    "type": t["type"],
                    "date": datetime.fromisoformat(t["date"]).date(),
                    "time": datetime.strptime(t["time"], "%H:%M").time(),
                    "text": t["text"]
                })
        nxt = meta.get("next_task_id", {})
        for k, v in nxt.items():
            next_task_id[int(k)] = int(v)
        ulo = meta.get("user_lang", {})
        for k, v in ulo.items():
            user_lang[int(k)] = v
        logger.info("Loaded reminders from %s", DATA_FILE)
    except Exception as e:
        logger.exception("Failed to load reminders: %s", e)


# ---------- HELPERS ----------
def get_lang(user_id: int) -> str:
    return user_lang.get(user_id, "oz")  # default lotin 'oz'


def generate_task_id(user_id: int) -> int:
    nid = next_task_id.get(user_id, 1)
    next_task_id[user_id] = nid + 1
    return nid


async def send_reminder_message(bot: Bot, user_id: int, r_type: str, text: str):
    try:
        if r_type == "private":
            await bot.send_message(user_id, lang_data[get_lang(user_id)]["reminder_msg"].format(text=text))
        elif r_type == "group":
            await bot.send_message(GROUP_USERNAME, lang_data[get_lang(user_id)]["reminder_msg"].format(text=text))
        elif r_type == "channel":
            await bot.send_message(CHANNEL_USERNAME, lang_data[get_lang(user_id)]["reminder_msg"].format(text=text))
    except Exception as e:
        logger.exception("Failed to send reminder message: %s", e)


async def schedule_reminder(bot: Bot, user_id: int, task_id: int, r_type: str, text: str, r_date: date, r_time: dtime):
    """
    Background coroutine that sleeps until the reminder time, then sends message.
    It is cancellable.
    """
    try:
        remind_dt = datetime.combine(r_date, r_time)
        now = datetime.now()
        wait_seconds = (remind_dt - now).total_seconds()
        if wait_seconds <= 0:
            logger.info("Reminder time passed for user %s task %s", user_id, task_id)
            return
        logger.info("Scheduling reminder uid=%s id=%s in %.1f seconds", user_id, task_id, wait_seconds)
        # Sleep in chunks to make cancellation more responsive for very long waits
        chunk = 60 * 60  # 1 hour
        remaining = wait_seconds
        while remaining > 0:
            to_sleep = min(chunk, remaining)
            await asyncio.sleep(to_sleep)
            remaining -= to_sleep
        await send_reminder_message(bot, user_id, r_type, text)
        # After sending, remove from storage
        user_tasks = tasks.get(user_id, [])
        tasks[user_id] = [t for t in user_tasks if t["id"] != task_id]
        reminder_tasks.get(user_id, {}).pop(task_id, None)
        save_all_to_file()
        logger.info("Reminder sent and removed uid=%s id=%s", user_id, task_id)
    except asyncio.CancelledError:
        logger.info("Reminder task cancelled uid=%s id=%s", user_id, task_id)
    except Exception as e:
        logger.exception("Error in schedule_reminder: %s", e)


# ---------- BOT SETUP ----------
bot = Bot(API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())


async def clean_and_edit(callback: CallbackQuery, text: str, markup=None):
    try:
        await callback.message.edit_reply_markup(reply_markup=None)
    except Exception:
        pass
    try:
        await callback.message.edit_text(text, reply_markup=markup)
    except Exception:
        await callback.message.answer(text, reply_markup=markup)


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
    save_all_to_file()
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
    for t in user_tasks:
        txt = f"{t['text']} ({t['date'].isoformat()} {t['time'].strftime('%H:%M')})"
        kb.button(text=txt, callback_data=f"delete_{t['id']}")
    kb.button(text=lang_data[lang]["cancel"], callback_data="cancel")
    kb.adjust(1)
    header = lang_data[lang].get("list_header", lang_data[lang]["view_delete_timer"])
    await clean_and_edit(call, header, kb.as_markup())
    await state.set_state(ReminderStates.viewing)
    await call.answer()


@dp.callback_query(F.data.startswith("type_"), StateFilter(ReminderStates.choosing_type))
async def choose_type(call: CallbackQuery, state: FSMContext):
    chosen = call.data.split("_")[1]
    await state.update_data(reminder_type=chosen)
    lang = get_lang(call.from_user.id)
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
    # We'll allow time for future today later after user chooses day
    await state.update_data(reminder_time=entered_time)
    kb = InlineKeyboardBuilder()
    kb.button(text=lang_data[lang]["today"], callback_data="day_today")
    kb.button(text=lang_data[lang]["future"], callback_data="day_future")
    kb.adjust(2)
    await message.answer(lang_data[lang]["choose_day"], reply_markup=kb.as_markup())
    await state.set_state(ReminderStates.choosing_day)


@dp.callback_query(F.data == "day_today", StateFilter(ReminderStates.choosing_day))
async def choose_day_today(call: CallbackQuery, state: FSMContext):
    now = datetime.now()
    data = await state.get_data()
    r_time: dtime = data["reminder_time"]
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
    r_time: dtime = data["reminder_time"]
    if datetime.combine(entered_date, r_time) <= datetime.now():
        await message.answer(lang_data[lang]["time_passed"])
        return
    await state.update_data(reminder_date=entered_date)
    await message.answer(lang_data[lang]["set_text"])
    await state.set_state(ReminderStates.entering_text)


@dp.message(StateFilter(ReminderStates.entering_text))
async def enter_text(message: Message, state: FSMContext):
    user_id = message.from_user.id
    lang = get_lang(user_id)
    data = await state.get_data()
    # safety: ensure fields present
    r_type = data.get("reminder_type")
    r_date = data.get("reminder_date")
    r_time = data.get("reminder_time")
    if not (r_type and r_date and r_time):
        await message.answer(lang_data[lang]["error_time"])
        await state.clear()
        return
    r_text = message.text.strip()
    task_id = generate_task_id(user_id)
    task_info = {"id": task_id, "type": r_type, "date": r_date, "time": r_time, "text": r_text}
    tasks.setdefault(user_id, []).append(task_info)
    # schedule background task
    bg = asyncio.create_task(schedule_reminder(bot, user_id, task_id, r_type, r_text, r_date, r_time))
    reminder_tasks.setdefault(user_id, {})[task_id] = bg
    save_all_to_file()
    await message.answer(lang_data[lang]["reminder_set"])
    await state.clear()
    await main_menu(user_id)


@dp.callback_query(StateFilter(ReminderStates.viewing), F.data.startswith("delete_"))
async def delete_timer(call: CallbackQuery, state: FSMContext):
    lang = get_lang(call.from_user.id)
    user_id = call.from_user.id
    chosen_id = int(call.data.split("_")[1])
    user_tasks = tasks.get(user_id, [])
    tasks[user_id] = [t for t in user_tasks if t["id"] != chosen_id]
    old = reminder_tasks.get(user_id, {}).pop(chosen_id, None)
    if old:
        old.cancel()
    save_all_to_file()
    await clean_and_edit(call, lang_data[lang]["reminder_deleted"])
    await edit_main_menu_callback(call)
    await state.clear()
    await call.answer()


@dp.callback_query(StateFilter(ReminderStates.viewing), F.data == "cancel")
async def cancel_view(call: CallbackQuery, state: FSMContext):
    await edit_main_menu_callback(call)
    await state.clear()
    await call.answer()


# ---------- Extra helper commands ----------
@dp.message(Command("myreminders"))
async def cmd_myreminders(message: Message):
    uid = message.from_user.id
    lang = get_lang(uid)
    user_tasks = tasks.get(uid, [])
    if not user_tasks:
        await message.answer(lang_data[lang]["no_reminders"])
        return
    text_lines = [lang_data[lang]["list_header"]]
    for t in user_tasks:
        text_lines.append(f"• ID {t['id']}: {t['text']} — {t['date'].isoformat()} {t['time'].strftime('%H:%M')} ({t['type']})")
    await message.answer("\n".join(text_lines))


@dp.message(Command("cancelall"))
async def cmd_cancelall(message: Message):
    uid = message.from_user.id
    lang = get_lang(uid)
    # cancel background tasks
    for tid, task in list(reminder_tasks.get(uid, {}).items()):
        try:
            task.cancel()
        except Exception:
            pass
    reminder_tasks[uid] = {}
    tasks[uid] = []
    save_all_to_file()
    await message.answer(lang_data[lang]["reminder_deleted"] + " (all)")


# ---------- ERRORS ----------
@dp.errors()
async def global_error_handler(update, exception):
    logger.exception("Update caused error: %s", exception)
    return True


# ---------- STARTUP: load persisted reminders and schedule upcoming ----------
async def restore_and_schedule_all():
    """Call on startup: load from file and schedule all future reminders."""
    load_all_from_file()
    scheduled = 0
    for uid, user_tasks in list(tasks.items()):
        for t in list(user_tasks):
            remind_dt = datetime.combine(t["date"], t["time"])
            if remind_dt <= datetime.now():
                # expired; remove
                tasks[uid] = [x for x in tasks[uid] if x["id"] != t["id"]]
                continue
            # schedule
            bg = asyncio.create_task(schedule_reminder(bot, uid, t["id"], t["type"], t["text"], t["date"], t["time"]))
            reminder_tasks.setdefault(uid, {})[t["id"]] = bg
            scheduled += 1
    if scheduled:
        logger.info("Restored and scheduled %d reminders", scheduled)
    save_all_to_file()


# ---------- MAIN ----------
async def main():
    logger.info("Starting bot...")
    await restore_and_schedule_all()
    try:
        await dp.start_polling(bot)
    finally:
        logger.info("Shutting down: cancelling background tasks")
        # cancel all reminder tasks on shutdown
        for uid_map in reminder_tasks.values():
            for task in uid_map.values():
                try:
                    task.cancel()
                except Exception:
                    pass
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Exited by user (KeyboardInterrupt)")
