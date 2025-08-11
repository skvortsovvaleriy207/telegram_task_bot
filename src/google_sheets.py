import gspread
from google.oauth2.service_account import Credentials
from datetime import datetime, timedelta
import pytz
from typing import List, Dict, Optional
import re
from config import (
    GOOGLE_SHEETS_CREDENTIALS_FILE, 
    SPREADSHEET_ID, 
    REGULAR_TASKS_SHEET, 
    ONE_TIME_TASKS_SHEET,
    TIMEZONE
)

class GoogleSheetsManager:
    def __init__(self):
        self.scope = [
            'https://spreadsheets.google.com/feeds',
            'https://www.googleapis.com/auth/drive'
        ]
        self.creds = Credentials.from_service_account_file(
            GOOGLE_SHEETS_CREDENTIALS_FILE, 
            scopes=self.scope
        )
        self.client = gspread.authorize(self.creds)
        self.spreadsheet = self.client.open_by_key(SPREADSHEET_ID)
        self.tz = pytz.timezone(TIMEZONE)

    def get_regular_tasks(self) -> List[Dict]:
        """Получить все регулярные задачи"""
        try:
            sheet = self.spreadsheet.worksheet(REGULAR_TASKS_SHEET)
            data = sheet.get_all_records()
            return data
        except Exception as e:
            print(f"Ошибка при получении регулярных задач: {e}")
            return []

    def get_one_time_tasks(self) -> List[Dict]:
        """Получить все разовые задачи"""
        try:
            sheet = self.spreadsheet.worksheet(ONE_TIME_TASKS_SHEET)
            data = sheet.get_all_records()
            return data
        except Exception as e:
            print(f"Ошибка при получении разовых задач: {e}")
            return []

    def add_one_time_task(self, task_text: str, assigned_by: str) -> bool:
        """Добавить разовую задачу"""
        try:
            sheet = self.spreadsheet.worksheet(ONE_TIME_TASKS_SHEET)
            current_time = datetime.now(self.tz).strftime("%Y-%m-%d %H:%M:%S")
            
            # Извлекаем дедлайн из текста задачи
            deadline = self._extract_deadline(task_text)
            
            row = [
                task_text,  # Описание задачи
                assigned_by,  # Постановщик
                current_time,  # Дата создания
                deadline,  # Дедлайн
                "Не выполнено",  # Статус
                ""  # Дата выполнения
            ]
            
            sheet.append_row(row)
            return True
        except Exception as e:
            print(f"Ошибка при добавлении разовой задачи: {e}")
            return False

    def mark_task_completed(self, task_type: str, row_index: int, completed_by: str) -> bool:
        """Отметить задачу как выполненную"""
        try:
            sheet_name = REGULAR_TASKS_SHEET if task_type == "regular" else ONE_TIME_TASKS_SHEET
            sheet = self.spreadsheet.worksheet(sheet_name)
            
            current_time = datetime.now(self.tz).strftime("%Y-%m-%d %H:%M:%S")
            
            if task_type == "regular":
                # Для регулярных задач обновляем статус
                sheet.update_cell(row_index, 5, "Выполнено")  # Предполагаем, что статус в 5-й колонке
                sheet.update_cell(row_index, 6, current_time)  # Дата выполнения в 6-й колонке
            else:
                # Для разовых задач обновляем статус и дату выполнения
                sheet.update_cell(row_index, 5, "Выполнено")
                sheet.update_cell(row_index, 6, current_time)
            
            return True
        except Exception as e:
            print(f"Ошибка при отметке задачи как выполненной: {e}")
            return False

    def get_tasks_due_today(self) -> List[Dict]:
        """Получить задачи, которые должны быть выполнены сегодня"""
        regular_tasks = self.get_regular_tasks()
        one_time_tasks = self.get_one_time_tasks()
        
        today = datetime.now(self.tz).date()
        due_tasks = []

        # Проверяем регулярные задачи
        for task in regular_tasks:
            if self._is_regular_task_due_today(task):
                task['type'] = 'regular'
                due_tasks.append(task)

        # Проверяем разовые задачи
        for task in one_time_tasks:
            if self._is_one_time_task_due_today(task):
                task['type'] = 'one_time'
                due_tasks.append(task)

        return due_tasks

    def _is_regular_task_due_today(self, task: Dict) -> bool:
        """Проверить, должна ли регулярная задача быть выполнена сегодня"""
        try:
            periodicity = task.get('Дата/Периодичность', '')
            if not periodicity:
                return False

            # Проверяем различные форматы периодичности
            if 'каждый день' in periodicity.lower():
                return True
            elif 'каждый месяц' in periodicity.lower():
                # Проверяем, сегодня ли нужное число месяца
                day_match = re.search(r'(\d+)\s*числа', periodicity)
                if day_match:
                    required_day = int(day_match.group(1))
                    today = datetime.now(self.tz).day
                    return today == required_day
            elif 'каждую неделю' in periodicity.lower():
                # Проверяем день недели
                day_match = re.search(r'(понедельник|вторник|среда|четверг|пятница|суббота|воскресенье)', periodicity.lower())
                if day_match:
                    weekday_map = {
                        'понедельник': 0, 'вторник': 1, 'среда': 2, 'четверг': 3,
                        'пятница': 4, 'суббота': 5, 'воскресенье': 6
                    }
                    required_weekday = weekday_map[day_match.group(1)]
                    today_weekday = datetime.now(self.tz).weekday()
                    return today_weekday == required_weekday

            return False
        except Exception as e:
            print(f"Ошибка при проверке регулярной задачи: {e}")
            return False

    def _is_one_time_task_due_today(self, task: Dict) -> bool:
        """Проверить, должна ли разовая задача быть выполнена сегодня"""
        try:
            deadline_str = task.get('Дедлайн', '')
            if not deadline_str:
                return False

            # Парсим дедлайн
            deadline = self._parse_deadline(deadline_str)
            if deadline:
                today = datetime.now(self.tz).date()
                return deadline.date() <= today

            return False
        except Exception as e:
            print(f"Ошибка при проверке разовой задачи: {e}")
            return False

    def _extract_deadline(self, task_text: str) -> str:
        """Извлечь дедлайн из текста задачи"""
        # Ищем паттерны типа "до 10 числа", "до 15.12", "до 2024-12-31"
        patterns = [
            r'до\s+(\d{1,2})\s*числа',
            r'до\s+(\d{1,2})\.(\d{1,2})',
            r'до\s+(\d{4})-(\d{1,2})-(\d{1,2})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, task_text, re.IGNORECASE)
            if match:
                if 'числа' in pattern:
                    day = int(match.group(1))
                    current_year = datetime.now(self.tz).year
                    current_month = datetime.now(self.tz).month
                    # Если день уже прошел в этом месяце, берем следующий месяц
                    if day < datetime.now(self.tz).day:
                        current_month += 1
                        if current_month > 12:
                            current_month = 1
                            current_year += 1
                    return f"{current_year}-{current_month:02d}-{day:02d}"
                elif len(match.groups()) == 2:
                    day, month = int(match.group(1)), int(match.group(2))
                    current_year = datetime.now(self.tz).year
                    return f"{current_year}-{month:02d}-{day:02d}"
                elif len(match.groups()) == 3:
                    year, month, day = int(match.group(1)), int(match.group(2)), int(match.group(3))
                    return f"{year}-{month:02d}-{day:02d}"
        
        # Если дедлайн не найден, устанавливаем на неделю вперед
        future_date = datetime.now(self.tz) + timedelta(days=7)
        return future_date.strftime("%Y-%m-%d")

    def _parse_deadline(self, deadline_str: str) -> Optional[datetime]:
        """Парсить строку дедлайна в datetime"""
        try:
            # Пробуем различные форматы
            formats = [
                "%Y-%m-%d",
                "%d.%m.%Y",
                "%d.%m.%y",
                "%Y-%m-%d %H:%M:%S"
            ]
            
            for fmt in formats:
                try:
                    return datetime.strptime(deadline_str, fmt).replace(tzinfo=self.tz)
                except ValueError:
                    continue
            
            return None
        except Exception:
            return None
