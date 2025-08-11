#!/usr/bin/env python3
"""
Скрипт для настройки Google Sheets с правильной структурой для Telegram Task Bot
"""

import gspread
from google.oauth2.service_account import Credentials
import os
from dotenv import load_dotenv

load_dotenv()

def setup_google_sheets():
    """Настройка Google Sheets с правильной структурой"""
    
    # Настройки
    credentials_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE', 'credentials.json')
    spreadsheet_id = os.getenv('SPREADSHEET_ID')
    
    if not os.path.exists(credentials_file):
        print(f"❌ Файл {credentials_file} не найден!")
        print("Скачайте credentials.json из Google Cloud Console")
        return False
    
    if not spreadsheet_id:
        print("❌ SPREADSHEET_ID не указан в .env файле!")
        return False
    
    try:
        # Подключение к Google Sheets
        scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        creds = Credentials.from_service_account_file(credentials_file, scopes=scope)
        client = gspread.authorize(creds)
        
        # Открываем таблицу
        spreadsheet = client.open_by_key(spreadsheet_id)
        print(f"✅ Подключение к таблице: {spreadsheet.title}")
        
        # Создаем или обновляем вкладку "Регулярные задачи"
        try:
            regular_sheet = spreadsheet.worksheet("Регулярные задачи")
            print("✅ Вкладка 'Регулярные задачи' уже существует")
        except gspread.WorksheetNotFound:
            regular_sheet = spreadsheet.add_worksheet(
                title="Регулярные задачи", 
                rows=100, 
                cols=6
            )
            print("✅ Создана вкладка 'Регулярные задачи'")
        
        # Устанавливаем заголовки для регулярных задач
        regular_headers = [
            "Имя", "id", "Дата/Периодичность", "Описание задачи", "Статус", "Дата выполнения"
        ]
        regular_sheet.update('A1:F1', [regular_headers])
        
        # Добавляем примеры данных
        example_regular_data = [
            ["Таня", "3434269", "5 числа каждого месяца", "Проверить отчеты", "Не выполнено", ""],
            ["Кира", "3334287", "Каждый день", "Ответ на сообщения на Авито", "Не выполнено", ""]
        ]
        regular_sheet.update('A2:F3', example_regular_data)
        
        # Создаем или обновляем вкладку "Разовые задачи"
        try:
            one_time_sheet = spreadsheet.worksheet("Разовые задачи")
            print("✅ Вкладка 'Разовые задачи' уже существует")
        except gspread.WorksheetNotFound:
            one_time_sheet = spreadsheet.add_worksheet(
                title="Разовые задачи", 
                rows=100, 
                cols=6
            )
            print("✅ Создана вкладка 'Разовые задачи'")
        
        # Устанавливаем заголовки для разовых задач
        one_time_headers = [
            "Описание задачи", "Постановщик", "Дата создания", "Дедлайн", "Статус", "Дата выполнения"
        ]
        one_time_sheet.update('A1:F1', [one_time_headers])
        
        # Добавляем пример данных
        example_one_time_data = [
            ["Оплатить счет за хостинг до 10 числа", "Иван", "2024-01-15 10:30:00", "2024-01-10", "Не выполнено", ""]
        ]
        one_time_sheet.update('A2:F2', example_one_time_data)
        
        print("\n🎉 Настройка Google Sheets завершена успешно!")
        print(f"📊 Таблица: {spreadsheet.title}")
        print(f"🔗 Ссылка: {spreadsheet.url}")
        
        return True
        
    except Exception as e:
        print(f"❌ Ошибка при настройке Google Sheets: {e}")
        return False

def create_sample_credentials():
    """Создание примера файла credentials.json"""
    sample_credentials = {
        "type": "service_account",
        "project_id": "your-project-id",
        "private_key_id": "your-private-key-id",
        "private_key": "-----BEGIN PRIVATE KEY-----\nYOUR_PRIVATE_KEY_HERE\n-----END PRIVATE KEY-----\n",
        "client_email": "your-service-account@your-project.iam.gserviceaccount.com",
        "client_id": "your-client-id",
        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
        "token_uri": "https://oauth2.googleapis.com/token",
        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
        "client_x509_cert_url": "https://www.googleapis.com/robot/v1/metadata/x509/your-service-account%40your-project.iam.gserviceaccount.com"
    }
    
    import json
    with open('credentials.example.json', 'w', encoding='utf-8') as f:
        json.dump(sample_credentials, f, indent=2)
    
    print("📄 Создан файл credentials.example.json")
    print("Скопируйте его в credentials.json и заполните реальными данными")

if __name__ == "__main__":
    print("🔧 Настройка Google Sheets для Telegram Task Bot")
    print("=" * 50)
    
    # Проверяем наличие credentials
    if not os.path.exists('credentials.json'):
        print("❌ Файл credentials.json не найден!")
        print("\nДля получения credentials.json:")
        print("1. Перейдите в Google Cloud Console")
        print("2. Создайте новый проект или выберите существующий")
        print("3. Включите Google Sheets API")
        print("4. Создайте Service Account")
        print("5. Скачайте JSON ключ и переименуйте в credentials.json")
        print("6. Предоставьте доступ к таблице для email из Service Account")
        
        create_sample = input("\nСоздать пример файла credentials.example.json? (y/n): ")
        if create_sample.lower() == 'y':
            create_sample_credentials()
        
        print("\nПосле настройки credentials.json запустите скрипт снова")
    else:
        setup_google_sheets()
