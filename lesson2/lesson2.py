import asyncio
import os
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from dotenv import load_dotenv
load_dotenv()
BOT_TOKEN = os.getenv("BOT_TOKEN")
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# --- Тексты кнопок (храним в константах, чтобы не путаться) ---
BTN_TODAY = "📅 Сегодня"
BTN_TOMORROW = "📅 Завтра"
BTN_WEEK = "📆 Неделя"
BTN_GROUP = "👥 Группа"


# --- Функция создания клавиатуры ---
def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=BTN_TODAY),KeyboardButton(text=BTN_TOMORROW) ],
            [KeyboardButton(text=BTN_WEEK),
             KeyboardButton(text=BTN_GROUP)],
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
    
    
# Обработчики кнопок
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
    print("Бот запущен...")
    await dp.start_polling(bot)
    
if __name__ == "__main__":
    asyncio.run(main())