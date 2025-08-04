import os
import asyncio
from telegram import Bot
from telegram.error import TelegramError
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

async def test_bot():
    """Тестирование бота"""
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token:
        print("Ошибка: Не найден токен бота Telegram")
        return
    
    bot = Bot(token=bot_token)
    
    try:
        async with bot:
            # Получаем информацию о боте
            bot_info = await bot.get_me()
            print(f"Бот: @{bot_info.username}")
            print(f"Имя: {bot_info.first_name}")
            print(f"ID: {bot_info.id}")
            
            # Получаем последние обновления
            updates = await bot.get_updates(limit=10)
            print(f"\nПоследние обновления: {len(updates)}")
            
            for i, update in enumerate(updates):
                if update.message:
                    chat = update.message.chat
                    print(f"Обновление {i+1}:")
                    print(f"  Чат: {chat.title or chat.username or chat.id}")
                    print(f"  Тип чата: {chat.type}")
                    print(f"  ID чата: {chat.id}")
                    print(f"  Сообщение: {update.message.text[:50]}...")
                    print()
            
            if not updates:
                print("Нет обновлений. Отправьте сообщение боту для тестирования.")
                
    except TelegramError as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    asyncio.run(test_bot()) 