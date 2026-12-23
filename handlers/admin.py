from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from database.db import get_user_count, get_global_stats, get_hardest_words

router = Router()

ADMIN_ID = 1059897141


@router.message(Command("users"))
async def users_handler(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    users = get_user_count()
    stats = get_global_stats()

    text = (
        f"👥 Пользователей: {users}\n\n"
        f"📊 Всего ответов: {stats['attempts']}\n"
        f"✅ Правильных: {stats['correct']}\n"
        f"❌ Неправильных: {stats['wrong']}"
    )

    hardest = get_hardest_words(5)

    if hardest:
        text += "\n\n🔥 Самые сложные слова:\n"

        for item in hardest:
            text += (
                f"\n• {item['word']} — "
                f"{item['wrong']} ошибок "
                f"из {item['attempts']} ответов"
            )

    await message.answer(text)