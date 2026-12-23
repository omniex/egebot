from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder
import random
from database.db import (
    register_user,
    add_answer,
    get_user_stats
)
from database.db import register_user
from services.words import get_random_word, load_words
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

router = Router()

user_stats = {}

def get_answer_keyboard(word: dict) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()

    options = list(enumerate(word["options"]))
    random.shuffle(options)

    for index, option in options:
        builder.button(
            text=option,
            callback_data=f"answer:{word['id']}:{index}"
        )

    builder.adjust(2)

    return builder.as_markup()

start_kb = InlineKeyboardMarkup(
    inline_keyboard=[[InlineKeyboardButton(text="Начать!", callback_data="new_word")]]
)

@router.message(Command("accent"))
async def accent_handler(message: Message):

    register_user(message.from_user.id)
    await message.answer("Нажимай кнопку снизу, чтобы начать!", reply_markup=start_kb)

@router.callback_query(F.data == "new_word")
async def new_word_handler(callback: CallbackQuery):
    word = get_random_word()

    stats = get_user_stats(callback.from_user.id)

    text = (
        f"✅ Правильно: {stats['correct']}  |  "
        f"❌ Ошибки: {stats['wrong']}\n\n"
        f"{word['word']}"
    )

    await callback.message.edit_text(
        text,
        reply_markup=get_answer_keyboard(word)
    )

    await callback.answer()


@router.callback_query(F.data.startswith("answer:"))
async def answer_handler(callback: CallbackQuery):

    _, word_id, answer_index = callback.data.split(":")

    word_id = int(word_id)
    answer_index = int(answer_index)

    words = load_words()

    word = next(
        (w for w in words if w["id"] == word_id),
        None
    )

    if word is None:
        await callback.answer("Слово не найдено", show_alert=True)
        return

    is_correct = answer_index == word["correct"]

    add_answer(
        user_id=callback.from_user.id,
        word_id=word["id"],
        word=word["word"],
        is_correct=is_correct
    )

    if is_correct:
        result = "Правильно!"
        await callback.answer(result)
    else:
        correct = word["options"][word["correct"]]
        result = f"Неправильно! Правильный вариант: {correct}"
        await callback.answer(result, show_alert=True)



    next_word = get_random_word()
    stats = get_user_stats(callback.from_user.id)

    text = (
        f"✅ Правильно: {stats['correct']}  |  "
        f"❌ Ошибки: {stats['wrong']}\n\n"
        f"{next_word['word']}"
    )

    await callback.message.edit_text(
        text,
        reply_markup=get_answer_keyboard(next_word)
    )