import os
import asyncio
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

async def test_user_api():
    """Тестирование подключения к Telegram User API"""
    
    # Получаем данные из переменных окружения
    api_id = os.getenv('TELEGRAM_API_ID')
    api_hash = os.getenv('TELEGRAM_API_HASH')
    phone = os.getenv('TELEGRAM_PHONE')
    
    if not all([api_id, api_hash, phone]):
        print("❌ Ошибка: Не найдены данные для подключения")
        print("Добавьте в файл .env:")
        print("TELEGRAM_API_ID=ваш_api_id")
        print("TELEGRAM_API_HASH=ваш_api_hash")
        print("TELEGRAM_PHONE=ваш_номер_телефона")
        return
    
    print("🔑 Данные для подключения найдены")
    print(f"📱 Телефон: {phone}")
    print(f"🆔 API ID: {api_id}")
    print(f"🔐 API Hash: {api_hash[:8]}...")
    
    # Создаем клиент
    client = TelegramClient(f'session_{phone}', api_id, api_hash)
    
    try:
        print("\n🚀 Подключаемся к Telegram...")
        await client.start(phone=phone)
        
        # Получаем информацию о пользователе
        me = await client.get_me()
        print(f"✅ Успешное подключение!")
        print(f"👤 Пользователь: {me.first_name} (@{me.username})")
        print(f"🆔 ID: {me.id}")
        
        # Получаем количество диалогов
        dialogs_count = 0
        async for dialog in client.iter_dialogs():
            dialogs_count += 1
            if dialogs_count <= 5:  # Показываем первые 5
                print(f"📋 {dialogs_count}. {dialog.name} (@{dialog.entity.username if hasattr(dialog.entity, 'username') else 'N/A'})")
        
        print(f"\n📊 Всего доступно диалогов: {dialogs_count}")
        print("✅ Тест подключения прошел успешно!")
        
    except SessionPasswordNeededError:
        print("🔐 Требуется двухфакторная аутентификация")
        password = input("Введите пароль двухфакторной аутентификации: ")
        try:
            await client.sign_in(password=password)
            print("✅ Успешная авторизация с 2FA!")
        except Exception as e:
            print(f"❌ Ошибка при вводе пароля: {e}")
            return
    
    except Exception as e:
        print(f"❌ Ошибка при подключении: {e}")
        return
    
    finally:
        await client.disconnect()
        print("🔌 Соединение закрыто")

if __name__ == "__main__":
    asyncio.run(test_user_api()) 