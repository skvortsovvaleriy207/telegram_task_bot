import asyncio
import logging
from datetime import datetime, time
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ContextTypes, filters
)
import pytz
from typing import Dict, List

from config import (
    TELEGRAM_TOKEN, ADMIN_USER_IDS, MANAGER_USER_IDS, 
    NOTIFICATION_HOUR, NOTIFICATION_MINUTE, TIMEZONE
)
from google_sheets import GoogleSheetsManager

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TaskBot:
    def __init__(self):
        self.sheets_manager = GoogleSheetsManager()
        self.tz = pytz.timezone(TIMEZONE)
        self.notification_job = None

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        welcome_text = f"Привет, {user_name}! 👋\n\n"
        welcome_text += "Я бот для управления задачами. Вот что я умею:\n\n"
        
        if user_id in ADMIN_USER_IDS:
            welcome_text += "🔹 Добавлять разовые задачи\n"
            welcome_text += "🔹 Просматривать список задач (/tasks)\n"
            welcome_text += "🔹 Получать уведомления о выполненных задачах\n\n"
        elif user_id in MANAGER_USER_IDS:
            welcome_text += "🔹 Добавлять разовые задачи\n"
            welcome_text += "🔹 Просматривать список задач (/tasks)\n"
            welcome_text += "🔹 Получать ежедневные напоминания\n\n"
        else:
            welcome_text += "🔹 Добавлять разовые задачи\n"
            welcome_text += "🔹 Просматривать список задач (/tasks)\n\n"
        
        welcome_text += "Используйте /help для получения справки."
        
        await update.message.reply_text(welcome_text)

    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = "📋 <b>Справка по командам:</b>\n\n"
        help_text += "/start - Начать работу с ботом\n"
        help_text += "/help - Показать эту справку\n"
        help_text += "/tasks - Показать список невыполненных задач\n"
        help_text += "\n<b>Добавление задач:</b>\n"
        help_text += "Просто напишите текст задачи, например:\n"
        help_text += "• \"Оплатить счет за хостинг до 10 числа\"\n"
        help_text += "• \"Утвердить SEO-мета-теги для сайта до 15.12\"\n"
        help_text += "• \"Проверить отчеты до 2024-12-31\"\n\n"
        help_text += "<b>Автоматические уведомления:</b>\n"
        help_text += "• Ежедневно в 9:00 - список задач на сегодня\n"
        help_text += "• При выполнении задач - уведомления руководителю"
        
        await update.message.reply_text(help_text, parse_mode='HTML')

    async def tasks_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /tasks"""
        user_id = update.effective_user.id
        
        # Получаем задачи на сегодня
        due_tasks = self.sheets_manager.get_tasks_due_today()
        
        if not due_tasks:
            await update.message.reply_text("✅ На сегодня нет задач для выполнения!")
            return
        
        tasks_text = "📋 <b>Задачи на сегодня:</b>\n\n"
        
        for i, task in enumerate(due_tasks, 1):
            task_type = task.get('type', 'unknown')
            
            if task_type == 'regular':
                tasks_text += f"{i}. 🔄 <b>Регулярная задача:</b>\n"
                tasks_text += f"   Исполнитель: {task.get('Имя', 'Не указан')}\n"
                tasks_text += f"   Задача: {task.get('Описание задачи', 'Не указано')}\n"
                tasks_text += f"   Периодичность: {task.get('Дата/Периодичность', 'Не указана')}\n\n"
            else:
                tasks_text += f"{i}. 📝 <b>Разовая задача:</b>\n"
                tasks_text += f"   Задача: {task.get('Описание задачи', 'Не указано')}\n"
                tasks_text += f"   Постановщик: {task.get('Постановщик', 'Не указан')}\n"
                tasks_text += f"   Дедлайн: {task.get('Дедлайн', 'Не указан')}\n\n"
        
        # Создаем кнопки для завершения задач
        keyboard = []
        for i, task in enumerate(due_tasks):
            task_type = task.get('type', 'unknown')
            callback_data = f"complete_{task_type}_{i+1}"
            keyboard.append([InlineKeyboardButton(f"✅ Завершить задачу {i+1}", callback_data=callback_data)])
        
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(tasks_text, parse_mode='HTML', reply_markup=reply_markup)

    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений для добавления задач"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        message_text = update.message.text
        
        # Проверяем, что пользователь имеет права на добавление задач
        if user_id not in ADMIN_USER_IDS and user_id not in MANAGER_USER_IDS:
            await update.message.reply_text(
                "❌ У вас нет прав для добавления задач. Обратитесь к администратору."
            )
            return
        
        # Добавляем задачу
        success = self.sheets_manager.add_one_time_task(message_text, user_name)
        
        if success:
            response_text = "✅ <b>Задача успешно добавлена!</b>\n\n"
            response_text += f"📝 <b>Описание:</b> {message_text}\n"
            response_text += f"👤 <b>Постановщик:</b> {user_name}\n"
            response_text += f"📅 <b>Добавлена:</b> {datetime.now(self.tz).strftime('%d.%m.%Y %H:%M')}"
            
            await update.message.reply_text(response_text, parse_mode='HTML')
        else:
            await update.message.reply_text(
                "❌ Произошла ошибка при добавлении задачи. Попробуйте позже."
            )

    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик нажатий на кнопки"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        if data.startswith("complete_"):
            # Обработка завершения задачи
            parts = data.split("_")
            if len(parts) >= 3:
                task_type = parts[1]
                task_index = int(parts[2]) - 1
                
                # Получаем список задач
                due_tasks = self.sheets_manager.get_tasks_due_today()
                
                if 0 <= task_index < len(due_tasks):
                    task = due_tasks[task_index]
                    
                    # Отмечаем задачу как выполненную
                    success = self.sheets_manager.mark_task_completed(task_type, task_index + 2, user_name)  # +2 для учета заголовков
                    
                    if success:
                        # Уведомляем пользователя
                        await query.edit_message_text(
                            f"✅ <b>Задача выполнена!</b>\n\n"
                            f"👤 Выполнил: {user_name}\n"
                            f"📝 Задача: {task.get('Описание задачи', 'Не указано')}",
                            parse_mode='HTML'
                        )
                        
                        # Уведомляем руководителей
                        await self._notify_managers_about_completion(task, user_name)
                    else:
                        await query.edit_message_text(
                            "❌ Произошла ошибка при отметке задачи как выполненной."
                        )
                else:
                    await query.edit_message_text("❌ Задача не найдена.")

    async def _notify_managers_about_completion(self, task: Dict, completed_by: str):
        """Уведомить руководителей о выполнении задачи"""
        task_type = task.get('type', 'unknown')
        
        if task_type == 'regular':
            notification_text = f"✅ <b>Регулярная задача выполнена!</b>\n\n"
            notification_text += f"👤 Исполнитель: {task.get('Имя', 'Не указан')}\n"
            notification_text += f"✅ Выполнил: {completed_by}\n"
            notification_text += f"📝 Задача: {task.get('Описание задачи', 'Не указано')}\n"
            notification_text += f"🔄 Периодичность: {task.get('Дата/Периодичность', 'Не указана')}"
        else:
            notification_text = f"✅ <b>Разовая задача выполнена!</b>\n\n"
            notification_text += f"👤 Постановщик: {task.get('Постановщик', 'Не указан')}\n"
            notification_text += f"✅ Выполнил: {completed_by}\n"
            notification_text += f"📝 Задача: {task.get('Описание задачи', 'Не указано')}\n"
            notification_text += f"📅 Дедлайн: {task.get('Дедлайн', 'Не указан')}"
        
        # Отправляем уведомления всем руководителям
        for manager_id in MANAGER_USER_IDS:
            try:
                await context.bot.send_message(
                    chat_id=manager_id,
                    text=notification_text,
                    parse_mode='HTML'
                )
            except Exception as e:
                logger.error(f"Ошибка при отправке уведомления менеджеру {manager_id}: {e}")

    async def send_daily_notifications(self, context: ContextTypes.DEFAULT_TYPE):
        """Отправка ежедневных уведомлений о задачах"""
        try:
            due_tasks = self.sheets_manager.get_tasks_due_today()
            
            if not due_tasks:
                # Если задач нет, отправляем уведомление об этом
                for user_id in set(ADMIN_USER_IDS + MANAGER_USER_IDS):
                    try:
                        await context.bot.send_message(
                            chat_id=user_id,
                            text="✅ <b>Доброе утро!</b>\n\nНа сегодня нет задач для выполнения.",
                            parse_mode='HTML'
                        )
                    except Exception as e:
                        logger.error(f"Ошибка при отправке уведомления пользователю {user_id}: {e}")
                return
            
            # Формируем список задач
            tasks_text = "🌅 <b>Доброе утро!</b>\n\n"
            tasks_text += f"📋 <b>Задачи на сегодня ({datetime.now(self.tz).strftime('%d.%m.%Y')}):</b>\n\n"
            
            for i, task in enumerate(due_tasks, 1):
                task_type = task.get('type', 'unknown')
                
                if task_type == 'regular':
                    tasks_text += f"{i}. 🔄 <b>Регулярная задача:</b>\n"
                    tasks_text += f"   👤 Исполнитель: {task.get('Имя', 'Не указан')}\n"
                    tasks_text += f"   📝 Задача: {task.get('Описание задачи', 'Не указано')}\n"
                    tasks_text += f"   🔄 Периодичность: {task.get('Дата/Периодичность', 'Не указана')}\n\n"
                else:
                    tasks_text += f"{i}. 📝 <b>Разовая задача:</b>\n"
                    tasks_text += f"   📝 Задача: {task.get('Описание задачи', 'Не указано')}\n"
                    tasks_text += f"   👤 Постановщик: {task.get('Постановщик', 'Не указан')}\n"
                    tasks_text += f"   📅 Дедлайн: {task.get('Дедлайн', 'Не указан')}\n\n"
            
            # Создаем кнопки для завершения задач
            keyboard = []
            for i, task in enumerate(due_tasks):
                task_type = task.get('type', 'unknown')
                callback_data = f"complete_{task_type}_{i+1}"
                keyboard.append([InlineKeyboardButton(f"✅ Завершить задачу {i+1}", callback_data=callback_data)])
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            # Отправляем уведомления всем пользователям
            for user_id in set(ADMIN_USER_IDS + MANAGER_USER_IDS):
                try:
                    await context.bot.send_message(
                        chat_id=user_id,
                        text=tasks_text,
                        parse_mode='HTML',
                        reply_markup=reply_markup
                    )
                except Exception as e:
                    logger.error(f"Ошибка при отправке уведомления пользователю {user_id}: {e}")
                    
        except Exception as e:
            logger.error(f"Ошибка при отправке ежедневных уведомлений: {e}")

    async def check_tasks_periodically(self, context: ContextTypes.DEFAULT_TYPE):
        """Периодическая проверка задач"""
        try:
            due_tasks = self.sheets_manager.get_tasks_due_today()
            
            # Отправляем уведомления только если есть задачи и сейчас время уведомлений
            current_time = datetime.now(self.tz).time()
            notification_time = time(NOTIFICATION_HOUR, NOTIFICATION_MINUTE)
            
            if due_tasks and current_time.hour == notification_time.hour and current_time.minute == notification_time.minute:
                await self.send_daily_notifications(context)
                
        except Exception as e:
            logger.error(f"Ошибка при периодической проверке задач: {e}")

    def run(self):
        """Запуск бота"""
        # Создаем приложение
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Добавляем обработчики
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("tasks", self.tasks_command))
        application.add_handler(CallbackQueryHandler(self.handle_callback))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Добавляем периодическую задачу для проверки задач
        job_queue = application.job_queue
        self.notification_job = job_queue.run_repeating(
            self.check_tasks_periodically,
            interval=1800,  # 30 минут
            first=10  # Запуск через 10 секунд после старта
        )
        
        # Запускаем бота
        logger.info("Бот запущен!")
        application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    bot = TaskBot()
    bot.run()
