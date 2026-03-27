import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv
from fake_api import FakeErpClient
erp = FakeErpClient

from db import DB #Импортируем наш класс


load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
DB_PATH = os.getenv("DB_PATH", "bot.db")#Путь к файлу БД


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()
db = DB(DB_PATH) #создаем объект БД


# --- Тексты кнопок (храним в константах, чтобы не путаться) ---
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "📅 Завтра"
BTN_WEEK = "📆 Неделя"
BTN_GROUP = "👥 Группа"
BTN_ADMIN = "✍️ Разработчику"
BTN_ME = "🙋моя группа"


# --- Функция создания клавиатуры ---
def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_TODAY),KeyboardButton(text=BTN_TOMORROW) ],
            [KeyboardButton(text=BTN_WEEK),
             KeyboardButton(text=BTN_GROUP)],
            [KeyboardButton(text=BTN_ADMIN)],
            [KeyboardButton(text=BTN_ME)]
        ],
        resize_keyboard=True,
    )
# --- Обработки ---
@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я бот расписания колледжа 🎓\n"
        "Нажми кнопку ниже, чтобы выбрать действие.",
        reply_markup=main_menu(),
    )
    
@dp.message(Command("setgroup"))
async def set_group_cmd(message: Message):
    await db.ensure_user(message.from_user.id)
    #Получаем текст после команды: "/setgroup ИП-23" -> "Ип-23"
    parts = (message.text or "").split(maxsplit=1)
    if len(parts) < 2:
        await message.answer("Напиши так: /setgroup ИП-23",reply_markup=main_menu())
        return
    group_name = parts[1].strip()
    await db.set_group(message.from_user.id, group_name)
    await message.answer(f"✅ Сохранено! твоя группа: {group_name}",reply_markup=main_menu())
    
@dp.message(F.text == BTN_ME)
async def btn_me(message: Message):
    await db.ensure_user(message.from_user.id)
    group = await db.get_group(message.from_user.id)
    if group:
        await message.answer(f"Твоя группа: {group}", reply_markup=main_menu())
    else:
        await message.answer("Группа не выбрана. Нажми 👥 Группа", reply_markup=main_menu())
        
@dp.message(F.text.in_({BTN_TODAY, BTN_TOMORROW, BTN_WEEK}))
async def schedule_stub(message: Message):
    group = await db.get_group(message.from_user.id)
    if not group:
        await message.answer("Сначала выбери группу: нажми 👥 Группа", reply_markup=main_menu())
        return
    await message.answer(f"Расписание для группы {group}: (скоро будет здесь)", reply_markup=main_menu())
# Обработчики кнопок
#Кнопка "Написать Разработчику"
@dp.message(F.text == BTN_ADMIN)
async def btn_admin(message: Message):
    await message.answer("Пиши сюда свои пожелания!", reply_markup=main_menu())
    
@dp.message(F.text == BTN_TODAY)
async def btn_today(message: Message):
    await message.answer("📅 Распасание на завтра: (Скоро будет здесь)", reply_markup=main_menu())
    
@dp.message(F.text == BTN_TOMORROW)
async def btn_tomorrow(message: Message):
    await message.answer("📅 Расписание на завтра: (скоро будет здесь)", reply_markup=main_menu())
    
@dp.message(F.text == BTN_WEEK)
async def btn_week(message: Message):
    await message.answer("📆 Расписагие на неделю: (скоро будет здесь)", reply_markup=main_menu() )
    
@dp.message(F.text == BTN_GROUP)
async def btn_group(message: Message):
    await message.answer("👥 Выбор группы: (скоро будет здесь)", reply_markup=main_menu())
    
# Любое другое сообщение
@dp.message(F.text)
async def unknown(message: Message):
    await message.answer("Не понял тебя. Используй кнопки внизу👇", reply_markup=main_menu())
    
async def main():
    await db.open() # Сначала открываем БД
    try:
        print("Бот запущен...")
        await dp.start_polling(bot)
    finally:
        await db.close() #Закрываем БД при остановке
        await bot.session.close()
    
if __name__ == "__main__":
    asyncio.run(main())