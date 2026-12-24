from aiogram import Router, Bot
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import Message

from database.db import get_user_count, get_users_ids

router = Router()

class announcement(StatesGroup):
    message = State()

ADMIN_ID = 1059897141


@router.message(Command("users"))
async def users_handler(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    users = get_user_count()

    text = (
        f"👥 Пользователей: {users}\n\n"
    )

    await message.answer(text)

state = State()

@router.message(Command("announce"))
async def announce_handler(message: Message, state: FSMContext):
    if message.from_user.id != ADMIN_ID:
        return
    await state.set_state(announcement.message)
    await message.answer("Напишите или отправьте сообщение для оповещения пользователей")

@router.message(announcement.message)
async def announcement_message_handler(message: Message, state: FSMContext, bot: Bot):
    users = get_users_ids()

    success = 0


    for user_id in users:
        await bot.copy_message(
            chat_id=user_id["user_id"],
            from_chat_id=message.chat.id,
            message_id=message.message_id
        )
        success += 1

    await message.answer(
        f"Рассылка завершена!\n\n"
        f"✅ Отправлено: {success}\n"
        f"❌ Ошибок: {get_user_count() - success}\n"
    )

    await state.clear()