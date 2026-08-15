"""Telegram-бот клієнт nomer.org/allUkraine.

Офіційний Telegram Bot API:
https://core.telegram.org/bots/api

Документація aiogram 3:
https://docs.aiogram.dev/en/latest/

FSM (скінченний автомат):
https://docs.aiogram.dev/en/latest/dispatcher/finite_state_machine/index.html

Фільтри:
https://docs.aiogram.dev/en/latest/dispatcher/filters/index.html

Створення бота через @BotFather:
https://core.telegram.org/bots/features#botfather
"""
import asyncio
import logging
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import (
    MemoryStorage,
)

from bot.api_client import APIClient
from bot.keyboards import (
    main_keyboard,
    search_keyboard,
    announcements_keyboard,
)

# Токен від @BotFather
# https://core.telegram.org/bots/tutorial#obtain-your-bot-token
BOT_TOKEN = "ТВІЙ_TELEGRAM_BOT_TOKEN"
API_BASE = (
    "http://127.0.0.1:8000/allUkraine"
)

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
user_clients: dict[int, APIClient] = {}


class LoginState(StatesGroup):
    waiting_username = State()
    waiting_password = State()


class SearchState(StatesGroup):
    waiting_region = State()
    waiting_city = State()
    waiting_street = State()
    waiting_building = State()
    waiting_corpus = State()


class PostState(StatesGroup):
    waiting_text = State()


class AnnouncementState(StatesGroup):
    waiting_title = State()
    waiting_text = State()
    waiting_type = State()


class ChatState(StatesGroup):
    waiting_message = State()


class PrivateMessageState(StatesGroup):
    waiting_text = State()
    in_dialog = State()


def get_client(tg_id: int) -> APIClient:
    if tg_id not in user_clients:
        user_clients[tg_id] = APIClient(
            API_BASE
        )
    return user_clients[tg_id]


def require_auth(func):
    async def wrapper(
        message: Message, *args, **kwargs
    ):
        client = get_client(
            message.from_user.id
        )
        if not client.token:
            await message.answer(
                "Спочатку увійди "
                "(/login або кнопка)."
            )
            return
        return await func(
            message, *args, **kwargs
        )
    return wrapper


@dp.message(Command("start", "help"))
async def cmd_start(message: Message):
    await message.answer(
        "<b>nomer.org/allUkraine</b>\n"
        "Довідник і соцмережа за адресою\n\n"
        "• Пошук людей по всій країні\n"
        "• Приватні повідомлення\n"
        "• Чат будинку, пости, оголошення\n\n"
        "Натисни «🔐 Увійти»",
        parse_mode="HTML",
        reply_markup=main_keyboard(),
    )


@dp.message(Command("login"))
@dp.message(F.text == "🔐 Увійти")
async def cmd_login(
    message: Message, state: FSMContext
):
    await state.set_state(
        LoginState.waiting_username
    )
    await message.answer(
        "Введи <b>username</b>:",
        parse_mode="HTML",
    )


@dp.message(LoginState.waiting_username)
async def process_username(
    message: Message, state: FSMContext
):
    await state.update_data(
        username=message.text.strip()
    )
    await state.set_state(
        LoginState.waiting_password
    )
    await message.answer(
        "Введи <b>пароль</b>:",
        parse_mode="HTML",
    )


@dp.message(LoginState.waiting_password)
async def process_password(
    message: Message, state: FSMContext
):
    data = await state.get_data()
    client = get_client(message.from_user.id)
    try:
        client.login(
            data["username"],
            message.text.strip(),
        )
        me = client.get_me()
        await message.answer(
            f"Вхід: <b>{me['username']}</b>\n"
            f"{me.get('full_address')}",
            parse_mode="HTML",
            reply_markup=main_keyboard(),
        )
    except Exception as e:
        await message.answer(
            f"Помилка входу: {e}"
        )
    finally:
        await state.clear()


@dp.message(F.text == "👤 Мій профіль")
@require_auth
async def cmd_me(message: Message):
    client = get_client(message.from_user.id)
    try:
        me = client.get_me()
        await message.answer(
            f"<b>{me['username']}</b>\n"
            f"{me.get('full_address')}\n",
            parse_mode="HTML",
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(F.text == "🔍 Пошук людей")
@require_auth
async def cmd_search_menu(message: Message):
    await message.answer(
        "Режим пошуку:",
        reply_markup=search_keyboard(),
    )


@dp.message(F.text == "🏠 Мій будинок")
@require_auth
async def search_my_building(message: Message):
    client = get_client(message.from_user.id)
    me = client.get_me()
    result = client.search_neighbors(
        postal_code=me["postal_code"],
        street=me["street"],
        building=me["building"],
    )
    await show_people(message, result)


@dp.message(F.text == "📮 Мій індекс")
@require_auth
async def search_by_index(message: Message):
    client = get_client(message.from_user.id)
    me = client.get_me()
    result = client.search_neighbors(
        postal_code=me["postal_code"]
    )
    await show_people(message, result)


@dp.message(F.text == "🇺🇦 Пошук по країні")
@require_auth
async def start_country_search(
    message: Message, state: FSMContext
):
    await state.set_state(
        SearchState.waiting_city
    )
    await message.answer(
        "Місто (або - пропустити):"
    )


@dp.message(SearchState.waiting_region)
async def process_region(
    message: Message, state: FSMContext
):
    if message.text.strip() != "-":
        await state.update_data(
            region=message.text.strip()
        )
    await state.set_state(
        SearchState.waiting_city
    )
    await message.answer(
        "Місто (або - пропустити):"
    )


@dp.message(SearchState.waiting_city)
async def process_city(
    message: Message, state: FSMContext
):
    if message.text.strip() != "-":
        await state.update_data(
            city=message.text.strip()
        )
    await state.set_state(
        SearchState.waiting_street
    )
    await message.answer("Вулиця (або -):")


@dp.message(SearchState.waiting_street)
async def process_street(
    message: Message, state: FSMContext
):
    if message.text.strip() != "-":
        await state.update_data(
            street=message.text.strip()
        )
    await state.set_state(
        SearchState.waiting_building
    )
    await message.answer("Будинок (або -):")


@dp.message(SearchState.waiting_building)
async def process_building(
    message: Message, state: FSMContext
):
    if message.text.strip() != "-":
        await state.update_data(
            building=message.text.strip()
        )
    await state.set_state(
        SearchState.waiting_corpus
    )
    await message.answer("Корпус (або -):")


@dp.message(SearchState.waiting_corpus)
async def process_corpus(
    message: Message, state: FSMContext
):
    data = await state.get_data()
    if message.text.strip() != "-":
        data["corpus"] = message.text.strip()
    if not data:
        await message.answer(
            "Потрібен хоча б 1 параметр.",
            reply_markup=main_keyboard(),
        )
        await state.clear()
        return
    client = get_client(message.from_user.id)
    try:
        result = client.search_neighbors(**data)
        await show_people(message, result)
    except Exception as e:
        await message.answer(
            f"Помилка: {e}",
            reply_markup=main_keyboard(),
        )
    finally:
        await state.clear()


async def show_people(
    message: Message, result: dict
):
    count = result.get("count", 0)
    people = result.get("results", [])
    if count == 0:
        await message.answer(
            "Нікого не знайдено.",
            reply_markup=main_keyboard(),
        )
        return
    text = f"Знайдено: <b>{count}</b>\n\n"
    for n in people[:20]:
        text += (
            f"• <b>{n['username']}</b> "
            f"(id={n['id']})\n"
            f"  {n.get('oblast') or n.get('region') or ''}, "
            f"  {n.get('city', '')}, "
            f"{n['street']}, "
            f"буд. {n['building']}\n\n"
        )
    text += "Написати: /pm &lt;id&gt; [текст]"
    await message.answer(
        text, parse_mode="HTML",
        reply_markup=main_keyboard(),
    )


@dp.message(F.text == "✉️ Повідомлення")
@require_auth
async def cmd_messages_menu(message: Message):
    client = get_client(message.from_user.id)
    try:
        data = client.get_conversations()
        results = data.get("results", [])
        if not results:
            await message.answer(
                "Немає діалогів.\n"
                "/pm &lt;id&gt; текст",
                parse_mode="HTML",
                reply_markup=main_keyboard(),
            )
            return
        text = "Діалоги:\n\n"
        for c in results[:15]:
            u = c["user"]
            last = c["last_message"]["text"][:50]
            text += (
                f"• <b>{u['username']}</b> "
                f"(id={u['id']})\n"
                f"  {last}\n\n"
            )
        text += (
            "/dialog &lt;id&gt;\n"
            "/pm &lt;id&gt; текст"
        )
        await message.answer(
            text, parse_mode="HTML",
            reply_markup=main_keyboard(),
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(Command("pm"))
@require_auth
async def cmd_pm(
    message: Message, state: FSMContext
):
    parts = (message.text or "").split(
        maxsplit=2
    )
    if len(parts) < 2:
        await message.answer(
            "Використання: "
            "/pm &lt;id&gt; [текст]",
            parse_mode="HTML",
        )
        return
    try:
        recipient_id = int(parts[1])
    except ValueError:
        await message.answer(
            "id має бути числом"
        )
        return
    if len(parts) >= 3:
        client = get_client(
            message.from_user.id
        )
        try:
            client.send_private_message(
                recipient_id, parts[2].strip(),
            )
            await message.answer(
                f"Надіслано id={recipient_id}"
            )
        except Exception as e:
            await message.answer(
                f"Помилка: {e}"
            )
    else:
        await state.set_state(
            PrivateMessageState.waiting_text
        )
        await state.update_data(
            recipient_id=recipient_id
        )
        await message.answer(
            f"Текст для id={recipient_id}:"
        )


@dp.message(PrivateMessageState.waiting_text)
@require_auth
async def process_pm_text(
    message: Message, state: FSMContext
):
    data = await state.get_data()
    rid = data.get("recipient_id")
    client = get_client(message.from_user.id)
    try:
        client.send_private_message(
            rid, message.text.strip()
        )
        await message.answer(
            f"Надіслано id={rid}",
            reply_markup=main_keyboard(),
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")
    finally:
        await state.clear()


@dp.message(Command("dialog"))
@require_auth
async def cmd_dialog(
    message: Message, state: FSMContext
):
    parts = (message.text or "").split()
    if len(parts) < 2:
        await message.answer(
            "Використання: /dialog &lt;id&gt;",
            parse_mode="HTML",
        )
        return
    try:
        other_id = int(parts[1])
    except ValueError:
        await message.answer(
            "id має бути числом"
        )
        return
    client = get_client(message.from_user.id)
    try:
        client.mark_read(other_id)
        messages = client.get_conversation(
            other_id
        )
        for m in (messages or [])[-20:]:
            who = (
                "Ти"
                if m["sender"]["id"] != other_id
                else m["sender"]["username"]
            )
            await message.answer(
                f"<b>{who}</b>:\n{m['text']}",
                parse_mode="HTML",
            )
        await state.set_state(
            PrivateMessageState.in_dialog
        )
        await state.update_data(
            dialog_user_id=other_id
        )
        await message.answer(
            f"Діалог id={other_id}. "
            f"/cancel — вийти."
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(PrivateMessageState.in_dialog)
@require_auth
async def process_dialog_message(
    message: Message, state: FSMContext
):
    if message.text and message.text.startswith(
        "/"
    ):
        return
    data = await state.get_data()
    other_id = data.get("dialog_user_id")
    client = get_client(message.from_user.id)
    try:
        client.send_private_message(
            other_id, message.text.strip()
        )
        await message.answer("OK")
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(F.text == "📝 Пости")
@require_auth
async def cmd_posts(message: Message):
    client = get_client(message.from_user.id)
    try:
        posts = client.get_posts(
            scope="building"
        )
        if not posts:
            await message.answer(
                "Немає постів. /newpost"
            )
            return
        for p in posts[:8]:
            await message.answer(
                f"<b>{p['author']['username']}</b>"
                f"\n{p['text'][:400]}",
                parse_mode="HTML",
            )
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(Command("newpost"))
@require_auth
async def cmd_newpost(
    message: Message, state: FSMContext
):
    await state.set_state(
        PostState.waiting_text
    )
    await message.answer("Текст поста:")


@dp.message(PostState.waiting_text)
async def process_post_text(
    message: Message, state: FSMContext
):
    client = get_client(message.from_user.id)
    try:
        post = client.create_post(
            message.text.strip()
        )
        await message.answer(
            f"Опубліковано id={post['id']}",
            reply_markup=main_keyboard(),
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")
    finally:
        await state.clear()


@dp.message(F.text == "📢 Оголошення")
@require_auth
async def cmd_ann_menu(message: Message):
    await message.answer(
        "Оголошення:",
        reply_markup=announcements_keyboard(),
    )


@dp.message(F.text == "📋 Всі оголошення")
@require_auth
async def show_all_ann(message: Message):
    await _show_ann(message)


@dp.message(
    F.text.in_({
        "💰 Продаж", "🔍 Шукаю",
        "⚠️ Попередження", "🛠️ Послуги",
    })
)
@require_auth
async def show_typed_ann(message: Message):
    type_map = {
        "💰 Продаж": "sale",
        "🔍 Шукаю": "buy",
        "⚠️ Попередження": "warning",
        "🛠️ Послуги": "service",
    }
    await _show_ann(
        message,
        ann_type=type_map.get(message.text),
    )


async def _show_ann(
    message: Message, ann_type: str = None
):
    client = get_client(message.from_user.id)
    try:
        items = client.get_announcements(
            scope="building", ann_type=ann_type,
        )
        if not items:
            await message.answer(
                "Немає оголошень.",
                reply_markup=(
                    announcements_keyboard()
                ),
            )
            return
        for a in items[:10]:
            await message.answer(
                f"<b>{a['title']}</b>\n"
                f"{a['text'][:300]}\n"
                f"— {a['author']['username']}",
                parse_mode="HTML",
            )
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(F.text == "➕ Створити оголошення")
@require_auth
async def start_create_ann(
    message: Message, state: FSMContext
):
    await state.set_state(
        AnnouncementState.waiting_title
    )
    await message.answer("Заголовок:")


@dp.message(AnnouncementState.waiting_title)
async def process_ann_title(
    message: Message, state: FSMContext
):
    await state.update_data(
        title=message.text.strip()
    )
    await state.set_state(
        AnnouncementState.waiting_text
    )
    await message.answer("Текст:")


@dp.message(AnnouncementState.waiting_text)
async def process_ann_text(
    message: Message, state: FSMContext
):
    await state.update_data(
        text=message.text.strip()
    )
    await state.set_state(
        AnnouncementState.waiting_type
    )
    await message.answer(
        "Тип: sale / buy / warning / "
        "service / event / other"
    )


@dp.message(AnnouncementState.waiting_type)
async def process_ann_type(
    message: Message, state: FSMContext
):
    data = await state.get_data()
    ann_type = message.text.strip().lower()
    allowed = (
        "sale", "buy", "warning",
        "lost_found", "service",
        "event", "other",
    )
    if ann_type not in allowed:
        ann_type = "other"
    client = get_client(message.from_user.id)
    try:
        a = client.create_announcement(
            title=data["title"],
            text=data["text"],
            announcement_type=ann_type,
        )
        await message.answer(
            f"Створено id={a['id']}",
            reply_markup=main_keyboard(),
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")
    finally:
        await state.clear()


@dp.message(F.text == "💬 Чат будинку")
@require_auth
async def cmd_chat(
    message: Message, state: FSMContext
):
    client = get_client(message.from_user.id)
    try:
        messages = client.get_chat_messages(
            limit=15
        )
        for m in messages or []:
            await message.answer(
                f"<b>{m['author']['username']}</b>"
                f"\n{m['text']}",
                parse_mode="HTML",
            )
        await state.set_state(
            ChatState.waiting_message
        )
        await message.answer(
            "Пиши повідомлення. "
            "/cancel — вийти."
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")




@dp.message(Command("link"))
@require_auth
async def cmd_link_tg(message: Message):
    """Привʼязати цей Telegram-акаунт до Django-юзера."""
    client = get_client(message.from_user.id)
    try:
        data = client.link_telegram(
            message.from_user.id
        )
        await message.answer(
            f"Telegram привʼязано: "
            f"{data.get('telegram_id')}"
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")

@dp.message(Command("cancel"))
async def cmd_cancel(
    message: Message, state: FSMContext
):
    await state.clear()
    await message.answer(
        "Скасовано.",
        reply_markup=main_keyboard(),
    )


@dp.message(ChatState.waiting_message)
@require_auth
async def process_chat_message(
    message: Message, state: FSMContext
):
    if message.text and message.text.startswith(
        "/"
    ):
        return
    client = get_client(message.from_user.id)
    try:
        client.send_chat_message(
            message.text.strip()
        )
        await message.answer(
            "Надіслано в чат будинку"
        )
    except Exception as e:
        await message.answer(f"Помилка: {e}")


@dp.message(F.text == "◀️ Назад")
async def go_back(
    message: Message, state: FSMContext
):
    await state.clear()
    await message.answer(
        "Меню",
        reply_markup=main_keyboard(),
    )


async def main():
    logging.info("Бот запущено")
    # https://docs.aiogram.dev/en/latest/dispatcher/index.html
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
