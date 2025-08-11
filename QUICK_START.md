# 🚀 Быстрый старт Telegram Task Bot

## 1. Создание Telegram бота

1. Найдите @BotFather в Telegram
2. Отправьте команду `/newbot`
3. Следуйте инструкциям и получите токен
4. Скопируйте токен

## 2. Настройка Google Sheets

### 2.1 Создание проекта в Google Cloud Console

1. Перейдите на [Google Cloud Console](https://console.cloud.google.com/)
2. Создайте новый проект или выберите существующий
3. Включите Google Sheets API:
   - Перейдите в "APIs & Services" > "Library"
   - Найдите "Google Sheets API" и включите его

### 2.2 Создание Service Account

1. Перейдите в "APIs & Services" > "Credentials"
2. Нажмите "Create Credentials" > "Service Account"
3. Заполните форму и создайте Service Account
4. Перейдите в созданный Service Account
5. Нажмите "Keys" > "Add Key" > "Create new key"
6. Выберите JSON формат и скачайте файл
7. Переименуйте файл в `credentials.json` и поместите в корень проекта

### 2.3 Создание Google Таблицы

1. Создайте новую Google Таблицу
2. Скопируйте ID таблицы из URL (часть между /d/ и /edit)
3. Предоставьте доступ к таблице для email из Service Account

## 3. Настройка проекта

### 3.1 Установка зависимостей
```bash
pip install -r requirements.txt
```

### 3.2 Настройка переменных окружения
```bash
cp env.example .env
```

Отредактируйте `.env` файл:
```env
TELEGRAM_TOKEN=ваш_токен_бота
ADMIN_USER_IDS=ваш_user_id
MANAGER_USER_IDS=ваш_user_id
SPREADSHEET_ID=id_вашей_таблицы
```

### 3.3 Получение User ID
```bash
python get_user_id.py
```
Отправьте сообщение боту и скопируйте User ID в `.env`

### 3.4 Настройка Google Sheets
```bash
python setup_google_sheets.py
```

## 4. Запуск бота

```bash
python main.py
```

## 5. Тестирование

1. Отправьте боту `/start`
2. Отправьте текстовое сообщение с задачей:
   ```
   Оплатить счет за хостинг до 10 числа
   ```
3. Используйте `/tasks` для просмотра задач

## 🔧 Структура файлов

```
telegram_task_bot/
├── main.py                 # Главный файл для запуска
├── requirements.txt        # Зависимости
├── .env                   # Конфигурация (создать из env.example)
├── credentials.json       # Google API credentials
├── src/
│   ├── __init__.py
│   ├── config.py          # Настройки
│   ├── google_sheets.py   # Работа с Google Sheets
│   └── bot.py            # Основной код бота
├── setup_google_sheets.py # Настройка таблиц
├── get_user_id.py        # Получение User ID
└── README.md             # Полная документация
```

## 🚨 Частые проблемы

### Ошибка "credentials.json not found"
- Убедитесь, что файл `credentials.json` находится в корне проекта
- Проверьте, что файл содержит валидный JSON

### Ошибка "SPREADSHEET_ID not found"
- Проверьте, что ID таблицы указан правильно в `.env`
- Убедитесь, что Service Account имеет доступ к таблице

### Ошибка "TELEGRAM_TOKEN not found"
- Проверьте, что токен бота указан правильно в `.env`
- Убедитесь, что бот не заблокирован

### Ошибка доступа к Google Sheets
- Предоставьте доступ к таблице для email из Service Account
- Проверьте, что Google Sheets API включен в проекте

## 📞 Поддержка

При возникновении проблем:
1. Проверьте логи в консоли
2. Убедитесь в правильности всех настроек
3. Проверьте доступ к Google Sheets
4. Обратитесь к полной документации в `README.md`
