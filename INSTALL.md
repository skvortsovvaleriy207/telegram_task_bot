# 📋 Инструкции по установке Telegram Task Bot

## Предварительные требования

- Python 3.8 или выше
- Telegram аккаунт
- Google аккаунт
- Доступ к интернету

## Пошаговая установка

### Шаг 1: Подготовка окружения

1. **Клонируйте или скачайте проект**
2. **Перейдите в директорию проекта:**
   ```bash
   cd telegram_task_bot
   ```

3. **Создайте виртуальное окружение (рекомендуется):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # или
   venv\Scripts\activate     # Windows
   ```

4. **Установите зависимости:**
   ```bash
   pip install -r requirements.txt
   ```

### Шаг 2: Создание Telegram бота

1. **Откройте Telegram и найдите @BotFather**
2. **Отправьте команду `/newbot`**
3. **Следуйте инструкциям:**
   - Введите имя бота (например: "Task Manager Bot")
   - Введите username бота (например: "task_manager_bot")
4. **Скопируйте полученный токен** (выглядит как `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### Шаг 3: Настройка Google Sheets API

#### 3.1 Создание проекта в Google Cloud Console

1. **Перейдите на [Google Cloud Console](https://console.cloud.google.com/)**
2. **Создайте новый проект:**
   - Нажмите на выпадающий список проектов
   - Выберите "New Project"
   - Введите название проекта (например: "Telegram Task Bot")
   - Нажмите "Create"

#### 3.2 Включение Google Sheets API

1. **В меню слева выберите "APIs & Services" > "Library"**
2. **Найдите "Google Sheets API"**
3. **Нажмите на него и затем "Enable"**

#### 3.3 Создание Service Account

1. **Перейдите в "APIs & Services" > "Credentials"**
2. **Нажмите "Create Credentials" > "Service Account"**
3. **Заполните форму:**
   - Service account name: "telegram-task-bot"
   - Service account ID: автоматически заполнится
   - Description: "Service account for Telegram Task Bot"
4. **Нажмите "Create and Continue"**
5. **На следующем экране нажмите "Continue"**
6. **На последнем экране нажмите "Done"**

#### 3.4 Создание ключа

1. **В списке Service Accounts найдите созданный аккаунт**
2. **Нажмите на него**
3. **Перейдите на вкладку "Keys"**
4. **Нажмите "Add Key" > "Create new key"**
5. **Выберите "JSON" и нажмите "Create"**
6. **Скачается файл - переименуйте его в `credentials.json`**
7. **Поместите файл в корень проекта**

### Шаг 4: Создание Google Таблицы

1. **Перейдите на [Google Sheets](https://sheets.google.com/)**
2. **Создайте новую таблицу**
3. **Скопируйте ID таблицы из URL:**
   - URL выглядит как: `https://docs.google.com/spreadsheets/d/1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms/edit`
   - ID: `1BxiMVs0XRA5nFMdKvBdBZjgmUUqptlbs74OgvE2upms`

4. **Предоставьте доступ к таблице:**
   - Нажмите "Share" в правом верхнем углу
   - В поле "Add people and groups" введите email из Service Account
   - Email находится в файле `credentials.json` в поле `client_email`
   - Дайте права "Editor"

### Шаг 5: Настройка конфигурации

1. **Скопируйте файл конфигурации:**
   ```bash
   cp env.example .env
   ```

2. **Отредактируйте файл `.env`:**
   ```env
   # Telegram Bot Configuration
   TELEGRAM_TOKEN=ваш_токен_бота_здесь
   
   # User IDs (comma-separated)
   ADMIN_USER_IDS=ваш_user_id_здесь
   MANAGER_USER_IDS=ваш_user_id_здесь
   
   # Google Sheets Configuration
   GOOGLE_SHEETS_CREDENTIALS_FILE=credentials.json
   SPREADSHEET_ID=id_вашей_таблицы_здесь
   REGULAR_TASKS_SHEET=Регулярные задачи
   ONE_TIME_TASKS_SHEET=Разовые задачи
   
   # Bot Settings
   CHECK_INTERVAL_MINUTES=30
   NOTIFICATION_HOUR=9
   NOTIFICATION_MINUTE=0
   
   # Timezone
   TIMEZONE=Europe/Moscow
   ```

### Шаг 6: Получение User ID

1. **Запустите скрипт для получения User ID:**
   ```bash
   python get_user_id.py
   ```

2. **Отправьте любое сообщение боту**
3. **Скопируйте полученный User ID**
4. **Вставьте его в `.env` файл в поля `ADMIN_USER_IDS` и `MANAGER_USER_IDS`**

### Шаг 7: Настройка Google Sheets

1. **Запустите скрипт настройки таблиц:**
   ```bash
   python setup_google_sheets.py
   ```

2. **Следуйте инструкциям на экране**

### Шаг 8: Запуск бота

1. **Запустите бота:**
   ```bash
   python main.py
   ```

2. **Проверьте работу:**
   - Отправьте боту `/start`
   - Отправьте текстовое сообщение с задачей
   - Используйте `/tasks` для просмотра задач

## Проверка установки

### Тест 1: Основные команды
- Отправьте `/start` - должно появиться приветствие
- Отправьте `/help` - должна появиться справка
- Отправьте `/tasks` - должен появиться список задач

### Тест 2: Добавление задач
- Отправьте: "Оплатить счет за хостинг до 10 числа"
- Бот должен подтвердить добавление задачи

### Тест 3: Google Sheets
- Откройте вашу Google Таблицу
- Проверьте, что появились вкладки "Регулярные задачи" и "Разовые задачи"
- Убедитесь, что задачи добавляются в таблицу

## Устранение неполадок

### Ошибка "ModuleNotFoundError"
```bash
pip install -r requirements.txt
```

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

## Дополнительные настройки

### Изменение времени уведомлений
В файле `.env` измените:
```env
NOTIFICATION_HOUR=9    # Час уведомлений (0-23)
NOTIFICATION_MINUTE=0  # Минута уведомлений (0-59)
```

### Изменение интервала проверки
```env
CHECK_INTERVAL_MINUTES=30  # Интервал в минутах
```

### Добавление новых пользователей
В файле `.env` добавьте User ID в соответствующие поля:
```env
ADMIN_USER_IDS=123456789,987654321
MANAGER_USER_IDS=111222333,444555666
```

## Поддержка

При возникновении проблем:
1. Проверьте логи в консоли
2. Убедитесь в правильности всех настроек
3. Проверьте доступ к Google Sheets
4. Обратитесь к документации в `README.md`
