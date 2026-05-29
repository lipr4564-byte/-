import asyncio
import os
from telethon import TelegramClient, errors
from telethon.sessions import StringSession

# ========== КОНФИГУРАЦИЯ (Данные берутся СТРОГО из панели хостинга) ==========
API_ID_ENV = os.getenv('API_ID')
API_HASH = os.getenv('API_HASH')
SESSION_STRING = os.getenv('SESSION_STRING')

# Имя фото на хостинге (должно лежать в корневой папке скрипта)
PHOTO_PATH = "gift.jpg"  

CAPTION = """🎁 I'll send any archival gift worth its own money (50 stars). More details in a private message.
————————————————————————————~~~
🎁 Отправлю любой архивный подарок по себе стоимости (50 звезд). Подробнее в лс"""

INTERVAL_HOURS = 1
SLEEP_BETWEEN_SENDS = 15      
# ==========================================================================

async def send_to_all_groups(client):
    """Отправляет фото + текст во все группы, где есть доступ."""
    dialogs = await client.get_dialogs()
    groups = [d for d in dialogs if d.is_group]
    
    print(f"\n🔁 Начинаем отправку. Найдено групп: {len(groups)}")
    
    success = 0
    failed = 0
    
    for group in groups:
        try:
            await client.send_file(
                group.id,
                PHOTO_PATH,
                caption=CAPTION,
                parse_mode=None
            )
            print(f"✅ {group.name} (ID: {group.id})")
            success += 1
            await asyncio.sleep(SLEEP_BETWEEN_SENDS)
        except errors.FloodWaitError as e:
            print(f"⏳ Флуд в {group.name}: ждём {e.seconds} сек")
            await asyncio.sleep(e.seconds)
            try:
                await client.send_file(group.id, PHOTO_PATH, caption=CAPTION)
                print(f"✅ {group.name} (повторно)")
                success += 1
            except Exception as e2:
                print(f"❌ {group.name}: повторная ошибка {e2}")
                failed += 1
        except Exception as e:
            print(f"❌ {group.name}: {e}")
            failed += 1
    
    print(f"📊 Цикл завершён: успешно {success}, ошибок {failed}")

async def main_loop():
    """Бесконечный цикл через String Session."""
    if not API_ID_ENV or not API_HASH:
        print("❌ ОШИБКА: Задайте API_ID и API_HASH в переменных окружения хостинга!")
        return
        
    if not SESSION_STRING:
        print("❌ ОШИБКА: Переменная SESSION_STRING не найдена в настройках хостинга!")
        return

    # Преобразуем API_ID в число
    api_id = int(API_ID_ENV)
    
    client = TelegramClient(StringSession(SESSION_STRING), api_id, API_HASH)
    await client.connect()
    
    if not await client.is_user_authorized():
        print("❌ ОШИБКА: Сессия не авторизована! Проверьте SESSION_STRING.")
        return
        
    me = await client.get_me()
    print(f"🔐 Успешный запуск от: {me.first_name} (@{me.username})")
    
    if not os.path.exists(PHOTO_PATH):
        print(f"❌ ОШИБКА: Файл фото не найден: {PHOTO_PATH}")
        return
    
    while True:
        try:
            await send_to_all_groups(client)
        except Exception as e:
            print(f"⚠️ Глобальная ошибка в цикле: {e}")
        
        print(f"\n💤 Ожидание {INTERVAL_HOURS} час(а/ов)...")
        await asyncio.sleep(INTERVAL_HOURS * 3600)

if __name__ == "__main__":
    asyncio.run(main_loop())
