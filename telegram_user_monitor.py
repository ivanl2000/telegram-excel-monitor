import os
import asyncio
import pandas as pd
from datetime import datetime, timedelta
from telethon import TelegramClient, events
from telethon.tl.types import Channel, Chat, User
from telethon.errors import SessionPasswordNeededError
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class TelegramUserMonitor:
    def __init__(self, api_id, api_hash, phone):
        """
        Инициализация клиента для работы с Telegram API пользователя
        
        Args:
            api_id (str): API ID от Telegram
            api_hash (str): API Hash от Telegram
            phone (str): Номер телефона аккаунта
        """
        self.api_id = api_id
        self.api_hash = api_hash
        self.phone = phone
        self.client = TelegramClient(f'session_{phone}', api_id, api_hash)
        self.messages_data = []
    
    async def start_client(self):
        """Запуск клиента и авторизация"""
        try:
            await self.client.start(phone=self.phone)
            print("✅ Клиент успешно подключен!")
            
            # Получаем информацию о пользователе
            me = await self.client.get_me()
            print(f"👤 Авторизован как: {me.first_name} (@{me.username})")
            
            return True
        except SessionPasswordNeededError:
            print("🔐 Требуется двухфакторная аутентификация")
            password = input("Введите пароль двухфакторной аутентификации: ")
            try:
                await self.client.sign_in(password=password)
                print("✅ Успешная авторизация с 2FA!")
                return True
            except Exception as e:
                print(f"❌ Ошибка при вводе пароля: {e}")
                return False
        except Exception as e:
            print(f"❌ Ошибка при подключении: {e}")
            return False
    
    async def get_dialogs(self):
        """Получение списка всех диалогов (чатов, каналов, групп)"""
        try:
            dialogs = []
            async for dialog in self.client.iter_dialogs():
                dialogs.append({
                    'id': dialog.id,
                    'name': dialog.name,
                    'username': dialog.entity.username if hasattr(dialog.entity, 'username') else None,
                    'type': type(dialog.entity).__name__,
                    'unread_count': dialog.unread_count
                })
            return dialogs
        except Exception as e:
            print(f"❌ Ошибка при получении диалогов: {e}")
            return []
    
    async def search_chat(self, query):
        """Поиск чата по названию или username"""
        try:
            dialogs = await self.get_dialogs()
            results = []
            
            query_lower = query.lower()
            for dialog in dialogs:
                if (query_lower in dialog['name'].lower() or 
                    (dialog['username'] and query_lower in dialog['username'].lower())):
                    results.append(dialog)
            
            return results
        except Exception as e:
            print(f"❌ Ошибка при поиске чата: {e}")
            return []
    
    async def get_chat_messages(self, chat_id, limit=100, offset_date=None):
        """
        Получение сообщений из чата
        
        Args:
            chat_id (int): ID чата
            limit (int): Количество сообщений
            offset_date (datetime): Дата, с которой начинать загрузку
        
        Returns:
            list: Список сообщений
        """
        try:
            messages = []
            entity = await self.client.get_entity(chat_id)
            
            print(f"📥 Загружаем сообщения из: {entity.title if hasattr(entity, 'title') else entity.first_name}")
            
            # Получаем сообщения
            async for message in self.client.iter_messages(
                entity, 
                limit=limit,
                offset_date=offset_date
            ):
                if message:
                    message_data = {
                        'message_id': message.id,
                        'date': message.date,
                        'from_user': message.sender.first_name if message.sender else 'Unknown',
                        'from_user_id': message.sender.id if message.sender else None,
                        'username': message.sender.username if message.sender else None,
                        'text': message.text or '',
                        'message_type': self._get_message_type(message),
                        'reply_to_message_id': message.reply_to.reply_to_msg_id if message.reply_to else None,
                        'forward_from': message.forward.from_id.user_id if message.forward else None,
                        'has_media': bool(message.media),
                        'media_type': self._get_media_type(message),
                        'views': message.views if hasattr(message, 'views') else None,
                        'forwards': message.forwards if hasattr(message, 'forwards') else None
                    }
                    messages.append(message_data)
                    
                    if len(messages) % 50 == 0:
                        print(f"📊 Загружено {len(messages)} сообщений...")
                    
                    if len(messages) >= limit:
                        break
            
            print(f"✅ Всего загружено {len(messages)} сообщений")
            return messages
            
        except Exception as e:
            print(f"❌ Ошибка при загрузке сообщений: {e}")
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
        elif message.poll:
            return 'poll'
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
        """Сохранение сообщений в Excel файл"""
        if not messages:
            print("❌ Нет сообщений для сохранения")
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
        
        print(f"💾 Сообщения сохранены в файл: {filename}")
        print(f"📊 Всего сохранено {len(messages)} сообщений")
    
    async def export_chat_to_excel(self, chat_id, limit=100, filename=None):
        """Основной метод для экспорта чата в Excel"""
        print("🚀 Начинаем загрузку сообщений из Telegram...")
        messages = await self.get_chat_messages(chat_id, limit)
        
        if messages:
            self.save_to_excel(messages, filename)
        else:
            print("❌ Не удалось загрузить сообщения")
    
    async def close(self):
        """Закрытие соединения"""
        await self.client.disconnect()
        print("🔌 Соединение закрыто")

async def main():
    """Основная функция"""
    # Получаем данные из переменных окружения
    api_id = os.getenv('TELEGRAM_API_ID')
    api_hash = os.getenv('TELEGRAM_API_HASH')
    phone = os.getenv('TELEGRAM_PHONE')
    
    if not all([api_id, api_hash, phone]):
        print("❌ Ошибка: Не найдены данные для подключения")
        print("Создайте файл .env и добавьте:")
        print("TELEGRAM_API_ID=ваш_api_id")
        print("TELEGRAM_API_HASH=ваш_api_hash")
        print("TELEGRAM_PHONE=ваш_номер_телефона")
        return
    
    # Создаем монитор
    monitor = TelegramUserMonitor(api_id, api_hash, phone)
    
    try:
        # Подключаемся к Telegram
        if not await monitor.start_client():
            return
        
        # Показываем доступные чаты
        print("\n📋 Доступные чаты:")
        dialogs = await monitor.get_dialogs()
        for i, dialog in enumerate(dialogs[:20]):  # Показываем первые 20
            print(f"{i+1}. {dialog['name']} (@{dialog['username']}) - {dialog['type']}")
        
        # Запрашиваем выбор чата
        choice = input("\nВыберите номер чата или введите username: ").strip()
        
        chat_id = None
        if choice.isdigit():
            # По номеру из списка
            index = int(choice) - 1
            if 0 <= index < len(dialogs):
                chat_id = dialogs[index]['id']
        else:
            # Поиск по username или названию
            results = await monitor.search_chat(choice)
            if results:
                print(f"\nНайдено {len(results)} чатов:")
                for i, result in enumerate(results):
                    print(f"{i+1}. {result['name']} (@{result['username']})")
                
                sub_choice = input("Выберите номер: ").strip()
                if sub_choice.isdigit():
                    index = int(sub_choice) - 1
                    if 0 <= index < len(results):
                        chat_id = results[index]['id']
        
        if not chat_id:
            print("❌ Чат не найден")
            return
        
        # Запрашиваем количество сообщений
        try:
            limit = int(input("Введите количество сообщений для загрузки (по умолчанию 100): ") or "100")
        except ValueError:
            limit = 100
        
        # Запрашиваем имя файла
        filename = input("Введите имя файла для сохранения (по умолчанию auto): ") or None
        
        # Выполняем экспорт
        await monitor.export_chat_to_excel(chat_id, limit, filename)
        
    finally:
        await monitor.close()

if __name__ == "__main__":
    asyncio.run(main()) 