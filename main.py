#!/usr/bin/env python3
"""
Telegram Task Bot - Бот для управления задачами с интеграцией Google Sheets

Основные функции:
1. Управление регулярными задачами (на основе Google Таблиц)
2. Обработка разовых задач (добавление, напоминание, завершение)
3. Автоматические уведомления и напоминания
"""

import sys
import os

# Добавляем src в путь для импорта модулей
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from bot import TaskBot

def main():
    """Главная функция для запуска бота"""
    try:
        print("🚀 Запуск Telegram Task Bot...")
        bot = TaskBot()
        bot.run()
    except KeyboardInterrupt:
        print("\n⏹️ Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Ошибка при запуске бота: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
