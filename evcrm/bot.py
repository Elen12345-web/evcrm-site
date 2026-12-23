import asyncio, os, django
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from asgiref.sync import sync_to_async

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from tasks.models import Driver, MileageRecord, FuelRecord
import datetime

TOKEN = "9194751647:AAH-4dnlRJFfco3ygyxyN9bG63MGdDUsXlw"

class DriverStates(StatesGroup):
    choosing_action = State()
    entering_odometer = State()
    entering_fuel = State()

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

@sync_to_async
def get_driver_by_tg(tg_id):
    return Driver.objects.filter(telegram_id=str(tg_id)).first()

@sync_to_async
def create_mileage(driver, odometer):
    return MileageRecord.objects.create(driver=driver, date=datetime.date.today(), odometer=odometer, is_day_off=False)

@sync_to_async
def create_fuel(driver, liters, cost):
    return FuelRecord.objects.create(driver=driver, date=datetime.date.today(), liters=liters, cost=cost)

@sync_to_async
def find_driver_by_surname(surname):
    return Driver.objects.filter(name__icontains=surname).first()

@sync_to_async
def save_tg_id(driver, tg_id):
    driver.telegram_id = str(tg_id)
    driver.save()

@dp.message(Command("register"))
async def register_handler(message: types.Message):
    args = message.text.split()
    if len(args) != 2:
        await message.answer("Напиши: `/register Фамилия`")
        return
    driver = await find_driver_by_surname(args[1])
    if driver:
        await save_tg_id(driver, message.from_user.id)
        await message.answer(f"✅ Привязан к {driver.name}")
    else:
        await message.answer("❌ Водитель не найден")

@dp.message(CommandStart())
async def start_handler(message: types.Message, state: FSMContext):
    driver = await get_driver_by_tg(message.from_user.id)
    if not driver:
        await message.answer("Привет! Напиши `/register ТвояФамилия`")
        return
    await message.answer(f"Привет, {driver.name}! Что внести?",
        reply_markup=types.ReplyKeyboardMarkup(keyboard=[
            [types.KeyboardButton(text="🚗 Внести пробег")],
            [types.KeyboardButton(text="⛽ Внести заправку")]
        ], resize_keyboard=True))
    await state.set_state(DriverStates.choosing_action)

@dp.message(F.text == "🚗 Внести пробег")
async def ask_odometer(message: types.Message, state: FSMContext):
    if not await get_driver_by_tg(message.from_user.id):
        await message.answer("Сначала `/register Фамилия`"); return
    await message.answer("Введи показания спидометра:")
    await state.set_state(DriverStates.entering_odometer)

@dp.message(DriverStates.entering_odometer)
async def save_odometer(message: types.Message, state: FSMContext):
    try:
        val = float(message.text.replace(',', '.'))
        driver = await get_driver_by_tg(message.from_user.id)
        await create_mileage(driver, val)
        await message.answer(f"✅ Пробег {val} км сохранён")
    except ValueError:
        await message.answer("❌ Введи число")
    await state.clear()
    await start_handler(message, state)

@dp.message(F.text == "⛽ Внести заправку")
async def ask_fuel(message: types.Message, state: FSMContext):
    if not await get_driver_by_tg(message.from_user.id):
        await message.answer("Сначала `/register Фамилия`"); return
    await message.answer("Введи литры и сумму через пробел (например: 40 110.50):")
    await state.set_state(DriverStates.entering_fuel)

@dp.message(DriverStates.entering_fuel)
async def save_fuel(message: types.Message, state: FSMContext):
    try:
        parts = message.text.replace(',', '.').split()
        if len(parts) != 2: raise ValueError
        liters, cost = float(parts[0]), float(parts[1])
        driver = await get_driver_by_tg(message.from_user.id)
        await create_fuel(driver, liters, cost)
        await message.answer(f"✅ Заправка: {liters} л на {cost} Br")
    except ValueError:
        await message.answer("❌ Формат: литры сумма")
    await state.clear()
    await start_handler(message, state)

async def main():
    print("Bot запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
