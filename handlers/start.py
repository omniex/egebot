from aiogram import Router
from aiogram.filters import CommandStart, Command
from aiogram.types import Message

from database.db import register_user

router = Router()

@router.message(CommandStart())
async def start_handler(message: Message):
    register_user(message.from_user.id)
    await message.answer(
        "Привет! Добро пожаловать в бота для подготовки к ЕГЭ.\n"
        "Пока что в моём функционале есть только проверка ударений.\n"
        "Чтобы начать практику используй команду:\n/accent\n"
    )

