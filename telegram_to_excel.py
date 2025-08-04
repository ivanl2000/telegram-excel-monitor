import os
import asyncio
import pandas as pd
from datetime import datetime
from telegram import Bot
from telegram.error import TelegramError
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class TelegramToExcel:
    def __init__(self, bot_token):
        """
        Инициализация класса для работы с Telegram API
        
        Args:
            bot_token (str): Токен бота Telegram
        """
        self.bot = Bot(token=bot_token)
        self.messages_data = []
    
    async def get_chat_messages(self, chat_id, limit=1000, offset_id=None):
        """
        Получение сообщений из чата
        
        Args:
            chat_id (int/str): ID чата или username
            limit (int): Максимальное количество сообщений для загрузки
            offset_id (int): ID сообщения, с которого начинать загрузку
        
        Returns:
            list: Список сообщений
        """
        try:
            messages = []
            async with self.bot:
                # Получаем информацию о чате
                chat = await self.bot.get_chat(chat_id)
                print(f"Загружаем сообщения из чата: {chat.title or chat.username or chat_id}")
                
                # Получаем сообщения через getUpdates
                updates = await self.bot.get_updates(limit=limit, offset=offset_id)
                for update in updates:
                    if update.message and update.message.chat.id == chat.id:
                        message = update.message
                    message_data = {
                        'message_id': message.message_id,
                        'date': message.date,
                        'from_user': message.from_user.username if message.from_user else 'Unknown',
                        'from_user_id': message.from_user.id if message.from_user else None,
                        'text': message.text or '',
                        'message_type': self._get_message_type(message),
                        'reply_to_message_id': message.reply_to_message.message_id if message.reply_to_message else None,
                        'forward_from': message.forward_from.username if message.forward_from else None,
                        'has_media': bool(message.photo or message.video or message.document or message.audio),
                        'media_type': self._get_media_type(message)
                    }
                    messages.append(message_data)
                    
                    if len(messages) % 100 == 0:
                        print(f"Загружено {len(messages)} сообщений...")
                    
                    if len(messages) >= limit:
                        break
            
            print(f"Всего загружено {len(messages)} сообщений")
            return messages
            
        except TelegramError as e:
            print(f"Ошибка при загрузке сообщений: {e}")
            return []
    
    def _get_message_type(self, message):
        """Определение типа сообщения"""
        if message.text:
            return 'text'
        elif message.photo:
            return 'photo'
        elif message.video:
            return 'video'
        elif message.document:
            return 'document'
        elif message.audio:
            return 'audio'
        elif message.voice:
            return 'voice'
        elif message.sticker:
            return 'sticker'
        else:
            return 'other'
    
    def _get_media_type(self, message):
        """Получение типа медиа"""
        if message.photo:
            return 'photo'
        elif message.video:
            return 'video'
        elif message.document:
            return 'document'
        elif message.audio:
            return 'audio'
        elif message.voice:
            return 'voice'
        elif message.sticker:
            return 'sticker'
        else:
            return None
    
    def save_to_excel(self, messages, filename=None):
        """
        Сохранение сообщений в Excel файл
        
        Args:
            messages (list): Список сообщений
            filename (str): Имя файла для сохранения
        """
        if not messages:
            print("Нет сообщений для сохранения")
            return
        
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"telegram_messages_{timestamp}.xlsx"
        
        # Создаем DataFrame
        df = pd.DataFrame(messages)
        
        # Конвертируем datetime в строку для лучшего отображения в Excel
        df['date'] = df['date'].dt.strftime('%Y-%m-%d %H:%M:%S')
        
        # Сохраняем в Excel
        with pd.ExcelWriter(filename, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Messages', index=False)
            
            # Автоматически подгоняем ширину столбцов
            worksheet = writer.sheets['Messages']
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        pass
                adjusted_width = min(max_length + 2, 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width
        
        print(f"Сообщения сохранены в файл: {filename}")
        print(f"Всего сохранено {len(messages)} сообщений")
    
    async def export_chat_to_excel(self, chat_id, limit=1000, filename=None):
        """
        Основной метод для экспорта чата в Excel
        
        Args:
            chat_id (int/str): ID чата или username
            limit (int): Максимальное количество сообщений
            filename (str): Имя файла для сохранения
        """
        print("Начинаем загрузку сообщений из Telegram...")
        messages = await self.get_chat_messages(chat_id, limit)
        
        if messages:
            self.save_to_excel(messages, filename)
        else:
            print("Не удалось загрузить сообщения")

async def main():
    """Основная функция"""
    # Получаем токен бота из переменных окружения
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not bot_token:
        print("Ошибка: Не найден токен бота Telegram")
        print("Создайте файл .env и добавьте в него: TELEGRAM_BOT_TOKEN=ваш_токен")
        return
    
    # Создаем экземпляр класса
    exporter = TelegramToExcel(bot_token)
    
    # Пример использования
    # Замените на ID вашего чата или username
    chat_id = input("Введите ID чата или username (например: @channel_name или -1001234567890): ").strip()
    
    # Убираем @ если пользователь ввел username
    if chat_id.startswith('@'):
        chat_id = chat_id[1:]
    
    # Запрашиваем количество сообщений
    try:
        limit = int(input("Введите количество сообщений для загрузки (по умолчанию 1000): ") or "1000")
    except ValueError:
        limit = 1000
    
    # Запрашиваем имя файла
    filename = input("Введите имя файла для сохранения (по умолчанию auto): ") or None
    
    # Выполняем экспорт
    await exporter.export_chat_to_excel(chat_id, limit, filename)

if __name__ == "__main__":
    asyncio.run(main()) 