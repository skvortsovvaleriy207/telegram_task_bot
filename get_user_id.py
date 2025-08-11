#!/usr/bin/env python3
"""
Скрипт для получения User ID пользователей Telegram
"""

import asyncio
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
import os
from dotenv import load_dotenv

load_dotenv()

class UserIDBot:
    def __init__(self):
        self.token = os.getenv('TELEGRAM_TOKEN')
        if not self.token:
            print("❌ TELEGRAM_TOKEN не найден в .env файле!")
            exit(1)
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик сообщений для получения User ID"""
        user = update.effective_user
        chat_id = update.effective_chat.id
        
        user_info = f"👤 <b>Информация о пользователе:</b>\n\n"
        user_info += f"🆔 <b>User ID:</b> <code>{user.id}</code>\n"
        user_info += f"👤 <b>Имя:</b> {user.first_name}\n"
        if user.last_name:
            user_info += f"👤 <b>Фамилия:</b> {user.last_name}\n"
        if user.username:
            user_info += f"🔗 <b>Username:</b> @{user.username}\n"
        user_info += f"💬 <b>Chat ID:</b> <code>{chat_id}</code>\n"
        
        user_info += f"\n📋 <b>Для .env файла:</b>\n"
        user_info += f"ADMIN_USER_IDS={user.id}\n"
        user_info += f"MANAGER_USER_IDS={user.id}"
        
        await update.message.reply_text(user_info, parse_mode='HTML')
    
    def run(self):
        """Запуск бота"""
        print("🔍 Запуск бота для получения User ID...")
        print("Отправьте любое сообщение боту, чтобы получить ваш User ID")
        print("Для остановки нажмите Ctrl+C")
        
        # Создаем приложение
        application = Application.builder().token(self.token).build()
        
        # Добавляем обработчик
        application.add_handler(MessageHandler(filters.ALL, self.handle_message))
        
        # Запускаем бота
        application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    bot = UserIDBot()
    try:
        bot.run()
    except KeyboardInterrupt:
        print("\n⏹️ Бот остановлен")
