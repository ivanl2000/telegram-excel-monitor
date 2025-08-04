import asyncio
import os
from telegram_to_excel import TelegramToExcel
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

async def simple_export():
    """
    Простой пример экспорта сообщений из Telegram в Excel
    """
    # Получаем токен из переменных окружения
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token:
        print("Ошибка: Не найден токен бота Telegram")
        print("Создайте файл .env и добавьте в него: TELEGRAM_BOT_TOKEN=ваш_токен")
        return
    
    # Создаем экспортер
    exporter = TelegramToExcel(bot_token)
    
    # Настройки экспорта (измените под свои нужды)
    chat_id = "@example_channel"  # Замените на ваш канал
    limit = 100  # Количество сообщений для загрузки
    filename = "my_telegram_messages.xlsx"  # Имя файла
    
    print(f"Начинаем экспорт из {chat_id}")
    print(f"Количество сообщений: {limit}")
    print(f"Файл для сохранения: {filename}")
    
    # Выполняем экспорт
    await exporter.export_chat_to_excel(chat_id, limit, filename)
    
    print("Экспорт завершен!")

if __name__ == "__main__":
    asyncio.run(simple_export()) 