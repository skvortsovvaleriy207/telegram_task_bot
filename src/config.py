import os
from dotenv import load_dotenv

load_dotenv()

# Telegram Bot settings
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')
ADMIN_USER_IDS = [int(id.strip()) for id in os.getenv('ADMIN_USER_IDS', '').split(',') if id.strip()]
MANAGER_USER_IDS = [int(id.strip()) for id in os.getenv('MANAGER_USER_IDS', '').split(',') if id.strip()]

# Google Sheets settings
GOOGLE_SHEETS_CREDENTIALS_FILE = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
SPREADSHEET_ID = os.getenv('SPREADSHEET_ID')
REGULAR_TASKS_SHEET = os.getenv('REGULAR_TASKS_SHEET', 'Регулярные задачи')
ONE_TIME_TASKS_SHEET = os.getenv('ONE_TIME_TASKS_SHEET', 'Разовые задачи')

# Bot settings
CHECK_INTERVAL_MINUTES = int(os.getenv('CHECK_INTERVAL_MINUTES', '30'))
NOTIFICATION_HOUR = int(os.getenv('NOTIFICATION_HOUR', '9'))
NOTIFICATION_MINUTE = int(os.getenv('NOTIFICATION_MINUTE', '0'))

# Timezone
TIMEZONE = os.getenv('TIMEZONE', 'Europe/Moscow')
