
import asyncio
import json
import os
from aiogram import Bot, Dispatcher, types, F
from aiogram.enums import ParseMode
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.utils.keyboard import InlineKeyboardBuilder

TOKEN = os.getenv("TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = Bot(token=TOKEN, parse_mode=ParseMode.HTML)
dp = Dispatcher(storage=MemoryStorage())

class LeadForm(StatesGroup):
    course = State()
    name = State()
    phone = State()
    time = State()

@dp.message(F.text.in_({"start", "/start"}))
async def start(message: Message, state: FSMContext):
    kb = InlineKeyboardBuilder()
    kb.button(text="🇬🇧 Английский язык", callback_data="course_English")
    kb.button(text="🧾 Подготовка к IELTS", callback_data="course_IELTS")
    kb.button(text="🔢 Математика", callback_data="course_Math")
    kb.button(text="⚙️ Физика", callback_data="course_Physics")
    kb.adjust(2)
    await message.answer(
        "👋 Добро пожаловать в <b>Yellow English School</b>!\nВыберите интересующий курс:",
        reply_markup=kb.as_markup()
    )
    await state.clear()

@dp.callback_query(F.data.startswith("course_"))
async def select_course(callback: CallbackQuery, state: FSMContext):
    course = callback.data.split("_")[1]
    await state.set_state(LeadForm.name)
    await state.update_data(course=course)
    await callback.message.answer(f"📚 Вы выбрали курс: <b>{course}</b>\n\nКак вас зовут?")
    await callback.answer()

@dp.message(LeadForm.name)
async def get_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await state.set_state(LeadForm.phone)
    await message.answer("📞 Укажите номер телефона:")

@dp.message(LeadForm.phone)
async def get_phone(message: Message, state: FSMContext):
    await state.update_data(phone=message.text)
    await state.set_state(LeadForm.time)

    kb = InlineKeyboardBuilder()
    kb.button(text="🌅 Утро", callback_data="time_Утро")
    kb.button(text="🌞 День", callback_data="time_День")
    kb.button(text="🌙 Вечер", callback_data="time_Вечер")
    kb.adjust(3)
    await message.answer("⏰ Когда вам удобно заниматься?", reply_markup=kb.as_markup())

@dp.callback_query(F.data.startswith("time_"))
async def get_time(callback: CallbackQuery, state: FSMContext):
    time = callback.data.split("_")[1]
    await state.update_data(time=time)

    data = await state.get_data()
    await state.clear()

    lead = {
        "course": data["course"],
        "name": data["name"],
        "phone": data["phone"],
        "time": data["time"],
        "tg_id": callback.from_user.id
    }

    try:
        with open("leads.json", "r", encoding="utf-8") as f:
            leads = json.load(f)
    except:
        leads = []

    leads.append(lead)
    with open("leads.json", "w", encoding="utf-8") as f:
        json.dump(leads, f, indent=2, ensure_ascii=False)

    text = (
        f"📥 <b>Новая заявка</b>\n"
        f"👤 Имя: {lead['name']}\n"
        f"📞 Телефон: {lead['phone']}\n"
        f"📚 Курс: {lead['course']}\n"
        f"🕒 Время: {lead['time']}"
    )
    await bot.send_message(chat_id=ADMIN_ID, text=text)

    await callback.message.answer("✅ Спасибо! Ваша заявка отправлена. Мы свяжемся с вами в ближайшее время.")
    await callback.answer()

@dp.message(F.text == "/лиды")
async def show_leads(message: Message):
    if message.from_user.id != ADMIN_ID:
        await message.answer("🚫 У вас нет доступа к этому разделу.")
        return

    try:
        with open("leads.json", "r", encoding="utf-8") as f:
            leads = json.load(f)
    except:
        leads = []

    if not leads:
        await message.answer("Пока заявок нет.")
        return

    text = "📋 <b>Список заявок:</b>\n"
    for i, lead in enumerate(leads[-10:], 1):
        text += (
            f"\n{i}. {lead['name']} | {lead['phone']} | {lead['course']} | {lead['time']}"
        )

    await message.answer(text)

async def main():
    print("🤖 Бот запущен!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
