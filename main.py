import asyncio
import json
import os
import sys
import random
from datetime import datetime
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.state import StatesGroup, State
from aiogram.fsm.context import FSMContext


# ==================== НАСТРОЙКИ БОТА ====================
TOKEN = "8518263272:AAFokKb6N1XW9Qych0GO4vNcMuRspG3aJfw"
BOT_VERSION = "6.0"
BOT_NAME = "Учебный бот"


dp = Dispatcher()


# ==================== JSON ФАЙЛЫ ====================
JSON_FILE = "bot_users.json"
INFO_FILE = "important_info.json"
CLEANING_FILE = "cleaning_schedule.json"
CONFIG_FILE = "bot_config.json"


# ==================== ФУНКЦИИ ДЛЯ РАБОТЫ С JSON ====================


def load_users():
    """Загружает список пользователей из JSON файла"""
    if os.path.exists(JSON_FILE):
        try:
            with open(JSON_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if "users" not in data:
                    data["users"] = []
                if "students" not in data:
                    data["students"] = []
                if "teachers" not in data:
                    data["teachers"] = []
                if "admins" not in data:
                    data["admins"] = []
                return data
        except Exception as e:
            print(f"Ошибка загрузки JSON: {e}")
            return {"users": [], "students": [], "teachers": [], "admins": []}
    return {"users": [], "students": [], "teachers": [], "admins": []}


def save_user(user_id, username=None, full_name=None, role="user", first_name="", last_name=""):
    """Сохраняет пользователя в JSON файл с именем и фамилией"""
    data = load_users()
    
    user_exists = False
    for user in data["users"]:
        if user["id"] == user_id:
            user_exists = True
            user["username"] = username
            user["full_name"] = full_name
            user["first_name"] = first_name if first_name else user.get("first_name", "")
            user["last_name"] = last_name if last_name else user.get("last_name", "")
            user["last_seen"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            break
    
    if not user_exists:
        new_user = {
            "id": user_id,
            "username": username,
            "full_name": full_name,
            "first_name": first_name,
            "last_name": last_name,
            "role": role,
            "first_seen": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "last_seen": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
            "actions": []
        }
        data["users"].append(new_user)
    
    try:
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения JSON: {e}")


def log_user_action(user_id, action):
    """Логирует действие пользователя"""
    data = load_users()
    
    for user in data["users"]:
        if user["id"] == user_id:
            if "actions" not in user:
                user["actions"] = []
            
            user["actions"].append({
                "action": action,
                "time": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            })
            
            if len(user["actions"]) > 50:
                user["actions"] = user["actions"][-50:]
            
            user["last_seen"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            break
    
    try:
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения JSON: {e}")


def update_user_info(user_id, first_name=None, last_name=None):
    """Обновляет имя и фамилию пользователя"""
    data = load_users()
    
    for user in data["users"]:
        if user["id"] == user_id:
            if first_name:
                user["first_name"] = first_name
            if last_name:
                user["last_name"] = last_name
            user["full_name"] = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            user["last_seen"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            break
    
    try:
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения JSON: {e}")


def update_user_role(user_id, role):
    """Обновляет роль пользователя (student/teacher/admin)"""
    data = load_users()
    
    for user in data["users"]:
        if user["id"] == user_id:
            user["role"] = role
            break
    
    if user_id in data.get("students", []):
        data["students"].remove(user_id)
    if user_id in data.get("teachers", []):
        data["teachers"].remove(user_id)
    if user_id in data.get("admins", []):
        data["admins"].remove(user_id)
    
    if role == "student":
        if "students" not in data:
            data["students"] = []
        data["students"].append(user_id)
    elif role == "teacher":
        if "teachers" not in data:
            data["teachers"] = []
        data["teachers"].append(user_id)
    elif role == "admin":
        if "admins" not in data:
            data["admins"] = []
        data["admins"].append(user_id)
    
    try:
        with open(JSON_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения JSON: {e}")


def get_all_users():
    """Возвращает список всех ID пользователей"""
    data = load_users()
    return [user["id"] for user in data.get("users", [])]


def get_students():
    """Возвращает список ID учеников из JSON файла"""
    data = load_users()
    return data.get("students", [])


def get_teachers():
    """Возвращает список ID учителей из JSON файла"""
    data = load_users()
    return data.get("teachers", [])


def get_admins():
    """Возвращает список ID администраторов из JSON файла"""
    data = load_users()
    return data.get("admins", [])


def get_user_info(user_id):
    """Возвращает информацию о пользователе по ID"""
    data = load_users()
    for user in data.get("users", []):
        if user["id"] == user_id:
            return user
    return None


def get_all_users_detailed():
    """Возвращает детальную информацию обо всех пользователях"""
    return load_users().get("users", [])


# ==================== ФУНКЦИИ ДЛЯ РАБОТЫ С ВАЖНОЙ ИНФОРМАЦИЕЙ ====================

def load_important_info():
    """Загружает важную информацию из JSON файла"""
    if os.path.exists(INFO_FILE):
        try:
            with open(INFO_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                if "messages" not in data:
                    data["messages"] = []
                return data
        except Exception as e:
            print(f"Ошибка загрузки важной информации: {e}")
            return {"messages": []}
    return {"messages": []}


def save_important_info(info_data):
    """Сохраняет важную информацию в JSON файл"""
    try:
        with open(INFO_FILE, 'w', encoding='utf-8') as f:
            json.dump(info_data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения важной информации: {e}")


def add_important_message(user_id, user_name, message_text):
    """Добавляет новое важное сообщение"""
    data = load_important_info()
    
    new_message = {
        "id": len(data["messages"]) + 1,
        "user_id": user_id,
        "user_name": user_name,
        "message": message_text,
        "date": datetime.now().strftime("%d.%m.%Y %H:%M:%S"),
        "edited": []
    }
    
    data["messages"].append(new_message)
    save_important_info(data)
    return new_message


def get_all_important_messages():
    """Возвращает все важные сообщения"""
    data = load_important_info()
    return data.get("messages", [])


def get_important_message_by_id(message_id):
    """Возвращает сообщение по ID"""
    data = load_important_info()
    for msg in data.get("messages", []):
        if msg["id"] == message_id:
            return msg
    return None


def update_important_message(message_id, new_text, editor_id, editor_name):
    """Обновляет важное сообщение"""
    data = load_important_info()
    
    for msg in data["messages"]:
        if msg["id"] == message_id:
            if "edited" not in msg:
                msg["edited"] = []
            
            msg["edited"].append({
                "old_text": msg["message"],
                "new_text": new_text,
                "editor_id": editor_id,
                "editor_name": editor_name,
                "date": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            })
            
            msg["message"] = new_text
            msg["last_edited"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
            msg["last_editor"] = editor_name
            break
    
    save_important_info(data)


def delete_important_message(message_id):
    """Удаляет важное сообщение по ID"""
    data = load_important_info()
    data["messages"] = [msg for msg in data["messages"] if msg["id"] != message_id]
    save_important_info(data)


# ==================== ФУНКЦИИ ДЛЯ РАБОТЫ С РАСПИСАНИЕМ УБОРКИ ====================

def load_cleaning_schedule():
    """Загружает расписание уборки из JSON файла"""
    default_schedule = {
        "Понедельник": "9А класс - Иванов И., Петров П.",
        "Вторник": "9Б класс - Сидорова М., Смирнова А.",
        "Среда": "9А класс - Козлов Д., Иванов И.",
        "Четверг": "9Б класс - Сидорова М., Козлов Д.",
        "Пятница": "9А класс - Петров П., Смирнова А.",
        "Суббота": "Дежурный класс - 9Б",
        "Воскресенье": "Выходной"
    }
    
    if os.path.exists(CLEANING_FILE):
        try:
            with open(CLEANING_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
        except Exception as e:
            print(f"Ошибка загрузки расписания уборки: {e}")
            return default_schedule
    else:
        save_cleaning_schedule(default_schedule)
        return default_schedule


def save_cleaning_schedule(schedule_data):
    """Сохраняет расписание уборки в JSON файл"""
    try:
        with open(CLEANING_FILE, 'w', encoding='utf-8') as f:
            json.dump(schedule_data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения расписания уборки: {e}")


def update_cleaning_day(day, new_text):
    """Обновляет расписание для конкретного дня"""
    schedule = load_cleaning_schedule()
    schedule[day] = new_text
    save_cleaning_schedule(schedule)
    return schedule


# ==================== ФУНКЦИИ ДЛЯ РАБОТЫ С КОНФИГУРАЦИЕЙ (ПАРОЛИ) ====================

def load_config():
    """Загружает конфигурацию бота из JSON файла"""
    default_config = {
        "student_password": "123",
        "teacher_password": "123",
        "admin_password": "admin123",
        "last_updated": datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    }
    
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data
        except Exception as e:
            print(f"Ошибка загрузки конфигурации: {e}")
            return default_config
    else:
        save_config(default_config)
        return default_config


def save_config(config_data):
    """Сохраняет конфигурацию бота в JSON файл"""
    try:
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
            json.dump(config_data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения конфигурации: {e}")


def update_password(role, new_password):
    """Обновляет пароль для указанной роли"""
    config = load_config()
    
    if role == "student":
        config["student_password"] = new_password
    elif role == "teacher":
        config["teacher_password"] = new_password
    elif role == "admin":
        config["admin_password"] = new_password
    
    config["last_updated"] = datetime.now().strftime("%d.%m.%Y %H:%M:%S")
    save_config(config)
    return config


config = load_config()
STUDENT_PASSWORD = config.get("student_password", "123")
TEACHER_PASSWORD = config.get("teacher_password", "123")
ADMIN_PASSWORD = config.get("admin_password", "admin123")


# ==================== ЗАГРУЗКА ID ИЗ JSON ПРИ ЗАПУСКЕ ====================
def load_data_on_startup():
    """Загружает данные при запуске бота"""
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    
    print("=" * 60)
    print(f"ЗАПУСК {BOT_NAME} v{BOT_VERSION}")
    print("=" * 60)
    print(f"Время запуска: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    print(f"Проверка JSON файла: {JSON_FILE}")
    
    if os.path.exists(JSON_FILE):
        file_size = os.path.getsize(JSON_FILE)
        print(f"JSON файл найден. Размер: {file_size} байт")
    else:
        print("JSON файл не найден. Будет создан новый при первой регистрации")
    
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    print("-" * 60)
    print(f"Загружено учеников: {len(STUDENT_IDS)}")
    print(f"Загружено учителей: {len(TEACHER_IDS)}")
    print(f"Загружено администраторов: {len(ADMIN_IDS)}")
    print("=" * 60)
    
    return STUDENT_IDS, TEACHER_IDS, ADMIN_IDS


STUDENT_IDS, TEACHER_IDS, ADMIN_IDS = load_data_on_startup()


# ==================== СОСТОЯНИЯ ДЛЯ РЕГИСТРАЦИИ ====================


class Registration(StatesGroup):
    waiting_for_first_name = State()
    waiting_for_last_name = State()
    waiting_for_role = State()


class StudentAuth(StatesGroup):
    waiting_password = State()


class TeacherAuth(StatesGroup):
    waiting_password = State()


class AdminAuth(StatesGroup):
    waiting_password =State()


class StudentAnnouncement(StatesGroup):
    waiting_for_announcement = State()


class TeacherAnnouncement(StatesGroup):
    waiting_for_announcement = State()


class AdminAnnouncement(StatesGroup):
    waiting_for_announcement = State()


class EditProfile(StatesGroup):
    waiting_for_new_first_name = State()
    waiting_for_new_last_name = State()


class ChangeUserRole(StatesGroup):
    waiting_for_user_id = State()
    waiting_for_new_role = State()


class AddImportantInfo(StatesGroup):
    waiting_for_info_text = State()


class EditImportantInfo(StatesGroup):
    waiting_for_message_id = State()
    waiting_for_new_text = State()


class EditCleaningSchedule(StatesGroup):
    waiting_for_day = State()
    waiting_for_new_text = State()


class ChangePassword(StatesGroup):
    waiting_for_role = State()
    waiting_for_new_password = State()


# ==================== СОСТОЯНИЯ ДЛЯ МИНИ-ИГР ====================

class GuessNumberGame(StatesGroup):
    waiting_for_guess = State()
    game_active = State()

class MathQuizGame(StatesGroup):
    waiting_for_answer = State()
    game_active = State()

# ==================== СОСТОЯНИЯ ДЛЯ МАФИИ ====================

class CreateMafiaRoom(StatesGroup):
    waiting_for_room_name = State()
    waiting_for_players_count = State()
    waiting_for_game_mode = State()

class JoinMafiaRoom(StatesGroup):
    waiting_for_room_id = State()

class MafiaGamePlay(StatesGroup):
    night_mafia = State()
    night_doctor = State()
    night_prostitute = State()
    day_voting = State()


# ==================== СОСТОЯНИЯ ДЛЯ БУНКЕРА ====================

class CreateBunkerRoom(StatesGroup):
    waiting_for_room_name = State()
    waiting_for_players_count = State()
    waiting_for_bunker_capacity = State()

class JoinBunkerRoom(StatesGroup):
    waiting_for_room_id = State()

class BunkerGamePlay(StatesGroup):
    discussion_phase = State()
    voting_phase = State()


# ==================== ДАННЫЕ ДЛЯ ИГР ====================

random_facts = [
    "Интересный факт: В Древней Греции учителей называли 'педагогами', что означало 'ведущий ребенка'.",
    "Интересный факт: Слово 'алгебра' происходит от арабского 'аль-джебр' из труда математика Аль-Хорезми.",
    "Интересный факт: Пифагор создал свою школу, где ученики 5 лет должны были молчать, прежде чем начать обучение.",
    "Интересный факт: Самая короткая война в истории длилась всего 38 минут между Великобританией и Занзибаром в 1896 году.",
    "Интересный факт: Температура молнии в 5 раз выше температуры поверхности Солнца.",
    "Интересный факт: Самый длинный алфавит в мире — камбоджийский, в нем 72 буквы.",
    "Интересный факт: Вода может кипеть и замерзать одновременно в определенных условиях (тройная точка).",
    "Интересный факт: Изначально Пикассо, Ван Гог и Моне не могли продать свои картины и жили в бедности.",
    "Интересный факт: Моцарт написал свою первую симфонию в 8 лет.",
    "Интересный факт: Томас Эдисон сделал более 1000 неудачных попыток, прежде чем изобрел лампочку.",
    "Интересный факт: Мозг человека генерирует достаточно электричества, чтобы зажечь лампочку.",
    "Интересный факт: Человеческий глаз различает около 10 миллионов цветов.",
    "Интересный факт: Улитки могут спать до 3 лет без еды.",
    "Интересный факт: Слоны — единственные млекопитающие, которые не умеют прыгать.",
    "Интересный факт: Синий кит весит как 30 слонов, а его язык весит как целый слон.",
    "Интересный факт: Бананы — это ягоды, а клубника — нет.",
    "Интересный факт: Самый большой живой организм на Земле — грибница в Орегоне площадью 9 км².",
    "Интересный факт: Эверест не самая высокая гора, если считать от центра Земли. Самая высокая — Чимборасо в Эквадоре.",
    "Интересный факт: 75% вулканов на Земле находятся в Тихом океане, образуя 'Огненное кольцо'.",
    "Интересный факт: Антарктида — самая большая пустыня в мире."
]

def generate_math_problem():
    operation = random.choice(["+", "-"])
    
    if operation == "+":
        a = random.randint(10, 50)
        b = random.randint(10, 50)
        answer = a + b
        problem = f"{a} + {b} = ?"
    else:
        a = random.randint(20, 50)
        b = random.randint(10, a - 5)
        answer = a - b
        problem = f"{a} - {b} = ?"
    
    return problem, answer


# ==================== ДАННЫЕ ДЛЯ КОМНАТ МАФИИ ====================

mafia_rooms = {}
mafia_room_counter = 1

mafia_role_info = {
    "mafia": {
        "name": "Мафия",
        "description": "Ночью мафия просыпается и выбирает одного игрока для убийства. Мафия может общаться между собой. Цель мафии - убить всех мирных жителей."
    },
    "citizen": {
        "name": "Мирный житель",
        "description": "Днем мирные жители участвуют в голосовании и пытаются вычислить мафию. Ночью мирные спят и не имеют особых способностей."
    },
    "doctor": {
        "name": "Доктор",
        "description": "Ночью доктор может лечить одного игрока. Если в этого игрока целилась мафия, он выживает. Доктор не может лечить себя."
    },
    "prostitute": {
        "name": "Проститутка",
        "description": "Ночью проститутка может посетить одного игрока. В эту ночь мафия не может убить посещенного игрока. Проститутка не может посещать себя."
    }
}

mafia_rules_text = """
ПРАВИЛА ИГРЫ МАФИЯ:

Игра делится на две фазы: день и ночь.

НОЧЬ:
- Мафия просыпается и выбирает жертву
- Доктор выбирает, кого лечить
- Проститутка выбирает, кого посетить

ДЕНЬ:
- Все игроки обсуждают, кто может быть мафией
- Проводится голосование
- Игрок, набравший большинство голосов, исключается из игры

ЦЕЛЬ ИГРЫ:
- Мафия: убить всех мирных жителей
- Мирные: найти и исключить всю мафию
"""

mafia_modes = {
    1: {
        "name": "Классика",
        "description": "Только мирные и мафия",
        "roles": ["Мафия", "Мирные"],
        "min_players": 4,
        "max_players": 8
    },
    2: {
        "name": "С доктором",
        "description": "Мирные, мафия и доктор",
        "roles": ["Мафия", "Доктор", "Мирные"],
        "min_players": 5,
        "max_players": 8
    },
    3: {
        "name": "Полная",
        "description": "Мирные, мафия, доктор и проститутка",
        "roles": ["Мафия", "Доктор", "Проститутка", "Мирные"],
        "min_players": 6,
        "max_players": 8
    }
}


class MafiaRoom:
    def __init__(self, room_id, room_name, creator_id, creator_name, max_players, game_mode):
        self.room_id = room_id
        self.room_name = room_name
        self.creator_id = creator_id
        self.creator_name = creator_name
        self.max_players = max_players
        self.game_mode = game_mode
        self.players = []
        self.status = "waiting"
        self.created_at = datetime.now().strftime("%H:%M")
        self.game = None
        
        self.players.append({"id": creator_id, "name": creator_name})
        
    def add_player(self, player_id, player_name):
        if len(self.players) >= self.max_players:
            return False, "Комната заполнена"
        
        if player_id in [p["id"] for p in self.players]:
            return False, "Вы уже в этой комнате"
        
        self.players.append({"id": player_id, "name": player_name})
        return True, f"Игрок {player_name} присоединился"
    
    def remove_player(self, player_id):
        self.players = [p for p in self.players if p["id"] != player_id]
        
    def get_player_count(self):
        return len(self.players)
    
    def get_min_players(self):
        return mafia_modes[self.game_mode]["min_players"]
    
    def can_start(self):
        return self.get_player_count() >= self.get_min_players()
    
    def get_mode_name(self):
        return mafia_modes[self.game_mode]["name"]
    
    def get_room_info(self):
        info = f"КОМНАТА: {self.room_name} (ID: {self.room_id})\n"
        info += f"Создатель: {self.creator_name}\n"
        info += f"Режим: {self.get_mode_name()}\n"
        info += f"Игроков: {self.get_player_count()}/{self.max_players}\n"
        info += f"Минимум для старта: {self.get_min_players()}\n"
        info += f"Статус: {'Ожидание' if self.status == 'waiting' else 'Игра идет'}\n\n"
        info += "ИГРОКИ:\n"
        for i, player in enumerate(self.players, 1):
            info += f"{i}. {player['name']}\n"
        return info
    
    def start_game(self):
        import random
        
        num_players = len(self.players)
        player_ids = [p["id"] for p in self.players]
        random.shuffle(player_ids)
        
        roles = []
        
        if self.game_mode == 1:
            num_mafia = 1 if num_players <= 5 else 2
            roles = ["mafia"] * num_mafia + ["citizen"] * (num_players - num_mafia)
        
        elif self.game_mode == 2:
            num_mafia = 1 if num_players <= 6 else 2
            roles = ["mafia"] * num_mafia + ["doctor"] * 1 + ["citizen"] * (num_players - num_mafia - 1)
        
        elif self.game_mode == 3:
            num_mafia = 1 if num_players <= 7 else 2
            roles = ["mafia"] * num_mafia + ["doctor"] * 1 + ["prostitute"] * 1 + ["citizen"] * (num_players - num_mafia - 2)
        
        random.shuffle(roles)
        
        self.game = MafiaGameData(self.room_id, player_ids, roles, self.players)
        self.status = "playing"
        
        return self.game


class MafiaGameData:
    def __init__(self, room_id, player_ids, roles, players_list):
        self.room_id = room_id
        self.players = players_list
        self.player_ids = player_ids
        self.roles = {}
        self.alive = []
        self.mafia = []
        self.citizens = []
        self.doctor = None
        self.prostitute = None
        self.phase = "night"
        self.night_actions = {
            "mafia": None,
            "doctor": None,
            "prostitute": None
        }
        self.votes = {}
        self.day_count = 0
        self.night_message_id = None
        self.game_message_id = None
        self.voting_message_id = None
        
        role_names = {
            "mafia": "Мафия",
            "citizen": "Мирный житель",
            "doctor": "Доктор",
            "prostitute": "Проститутка"
        }
        
        role_descriptions = {
            "mafia": "Ночью вы можете убить одного игрока. Общайтесь с другими мафиози.",
            "citizen": "Днем вы голосуете за исключение мафии. У вас нет особых способностей.",
            "doctor": "Ночью вы можете лечить одного игрока. Если мафия пыталась убить его, он выживает. Нельзя лечить себя.",
            "prostitute": "Ночью вы можете посетить одного игрока. В эту ночь мафия не может убить его. Нельзя посещать себя."
        }
        
        for i, player_id in enumerate(player_ids):
            role = roles[i]
            self.roles[player_id] = role
            self.alive.append(player_id)
            
            if role == "mafia":
                self.mafia.append(player_id)
            elif role == "citizen":
                self.citizens.append(player_id)
            elif role == "doctor":
                self.doctor = player_id
            elif role == "prostitute":
                self.prostitute = player_id
        
        self.night_actions = {
            "mafia": None,
            "doctor": None,
            "prostitute": None
        }
        
        self.role_descriptions = role_descriptions
        self.role_names = role_names
    
    def get_role_name(self, player_id):
        role = self.roles.get(player_id, "unknown")
        names = {
            "mafia": "Мафия",
            "citizen": "Мирный житель",
            "doctor": "Доктор",
            "prostitute": "Проститутка",
            "unknown": "Неизвестно"
        }
        return names.get(role, "Неизвестно")
    
    def get_role_description(self, player_id):
        role = self.roles.get(player_id, "unknown")
        return self.role_descriptions.get(role, "")
    
    def is_alive(self, player_id):
        return player_id in self.alive
    
    def get_player_name(self, player_id):
        for player in self.players:
            if player["id"] == player_id:
                return player["name"]
        return f"Игрок {player_id}"
    
    def night_action(self, player_id, target_id, action_type):
        if action_type == "mafia":
            if player_id in self.mafia:
                self.night_actions["mafia"] = target_id
                return True, "Мафия выбрала цель"
        elif action_type == "doctor":
            if player_id == self.doctor:
                self.night_actions["doctor"] = target_id
                return True, "Доктор выбрал пациента"
        elif action_type == "prostitute":
            if player_id == self.prostitute:
                self.night_actions["prostitute"] = target_id
                return True, "Проститутка выбрала цель"
        return False, "Нельзя выполнить действие"
    
    def resolve_night(self):
        mafia_target = self.night_actions.get("mafia")
        doctor_target = self.night_actions.get("doctor")
        prostitute_target = self.night_actions.get("prostitute")
        
        killed = None
        messages = []
        
        if prostitute_target and prostitute_target in self.alive:
            messages.append(f"Проститутка посетила игрока {self.get_player_name(prostitute_target)}")
            if mafia_target == prostitute_target:
                messages.append(f"Мафия не смогла убить - игрока посетила проститутка")
                mafia_target = None
        
        if doctor_target and doctor_target in self.alive:
            messages.append(f"Доктор лечил игрока {self.get_player_name(doctor_target)}")
            if mafia_target == doctor_target:
                messages.append(f"Доктор спас игрока от мафии")
                mafia_target = None
        
        if mafia_target and mafia_target in self.alive:
            self.alive.remove(mafia_target)
            killed = mafia_target
            messages.append(f"Мафия убила игрока {self.get_player_name(mafia_target)}")
        else:
            messages.append("Ночь прошла без жертв")
        
        self.night_actions = {
            "mafia": None,
            "doctor": None,
            "prostitute": None
        }
        
        return killed, "\n".join(messages)
    
    def vote(self, voter_id, target_id):
        if voter_id in self.alive and target_id in self.alive and voter_id != target_id:
            self.votes[voter_id] = target_id
            return True
        return False
    
    def resolve_voting(self):
        if not self.votes:
            return None, "Никто не проголосовал"
        
        vote_count = {}
        for target in self.votes.values():
            vote_count[target] = vote_count.get(target, 0) + 1
        
        max_votes = max(vote_count.values())
        candidates = [p for p, v in vote_count.items() if v == max_votes]
        
        if len(candidates) == 1:
            eliminated = candidates[0]
            if eliminated in self.alive:
                self.alive.remove(eliminated)
            eliminated_name = self.get_player_name(eliminated)
            self.votes = {}
            return eliminated, f"Игрок {eliminated_name} исключен голосованием"
        else:
            self.votes = {}
            return None, "Ничья! Переголосование"
    
    def check_winner(self):
        mafia_alive = [p for p in self.alive if p in self.mafia]
        citizens_alive = [p for p in self.alive if p not in self.mafia]
        
        if not mafia_alive:
            return "citizens", "Мирные жители победили! Мафия уничтожена."
        elif len(mafia_alive) >= len(citizens_alive):
            return "mafia", "Мафия победила! Мирных жителей больше не осталось."
        else:
            return None, "Игра продолжается"
    
    def get_game_status(self):
        status = f"День {self.day_count}\n\n"
        status += f"Живых игроков: {len(self.alive)}\n"
        status += f"Фаза: {'Ночь' if self.phase == 'night' else 'День'}\n\n"
        status += "Игроки:\n"
        
        for player in self.players:
            name = player["name"]
            player_id = player["id"]
            if player_id in self.alive:
                status += f"• {name} (жив)\n"
            else:
                status += f"• {name} (мертв)\n"
        
        return status


# ==================== ДАННЫЕ ДЛЯ ИГРЫ БУНКЕР ====================

bunker_rooms = {}
bunker_room_counter = 1

bunker_professions = [
    "Врач", "Инженер", "Учитель", "Строитель", "Фермер", "Повар", 
    "Электрик", "Слесарь", "Водитель", "Программист", "Военный", 
    "Полицейский", "Пожарный", "Ученый", "Биолог", "Химик", 
    "Геолог", "Метеоролог", "Психолог", "Социолог", "Историк",
    "Архитектор", "Дизайнер", "Художник", "Музыкант", "Писатель",
    "Журналист", "Адвокат", "Экономист", "Бухгалтер", "Менеджер"
]

bunker_health = [
    "Отличное здоровье", "Хорошее здоровье", "Среднее здоровье",
    "Есть хронические заболевания", "Аллергия", "Проблемы с сердцем",
    "Диабет", "Астма", "Ослаблен после болезни", "Инвалидность",
    "Беременность", "Травма", "Плохое зрение", "Плохой слух"
]

bunker_psycho = [
    "Уравновешенный", "Стрессоустойчивый", "Оптимист", "Пессимист",
    "Тревожный", "Агрессивный", "Спокойный", "Общительный", "Замкнутый",
    "Лидерские качества", "Подчиняемость", "Инициативный", "Пассивный",
    "Добрый", "Злой", "Хитрый", "Честный", "Лживый"
]

bunker_hobbies = [
    "Рыбалка", "Охота", "Садоводство", "Кулинария", "Шитье", "Вязание",
    "Столярное дело", "Ремонт техники", "Программирование", "Чтение",
    "Спорт", "Медитация", "Рисование", "Музыка", "Туризм", "Выживание",
    "Медицина", "Психология", "История", "География", "Астрономия"
]

bunker_sex = ["Мужской", "Женский"]

bunker_age = list(range(16, 81))

bunker_items = [
    "Аптечка", "Нож", "Топор", "Пила", "Веревка", "Спички", "Зажигалка",
    "Фонарик", "Батарейки", "Палатка", "Спальник", "Консервы", "Вода",
    "Семена", "Инструменты", "Книги", "Карты", "Компас", "Рация",
    "Генератор", "Солнечная батарея", "Фильтр для воды", "Оружие",
    "Снаряжение", "Лекарства", "Витамины", "Теплая одежда"
]

bunker_extra = [
    "Владеет навыками выживания", "Знает несколько языков", "Имеет связи",
    "Религиозный лидер", "Ветеран", "Беженец", "Преступник в прошлом",
    "Политик", "Известная личность", "Талантливый переговорщик",
    "Хорошо готовит", "Умеет строить", "Разбирается в технике",
    "Знает лекарственные растения", "Умеет ориентироваться на местности",
    "Хороший стрелок", "Физически сильный", "Быстро бегает"
]

bunker_rules_text = """
ПРАВИЛА ИГРЫ БУНКЕР:

Мир погиб в катастрофе. Есть бункер, но места в нем меньше, чем выживших.

Каждый игрок получает карточку с характеристиками:
• Пол и возраст
• Профессия
• Физическое состояние
• Психологическое состояние
• Хобби/навыки
• Дополнительная информация
• Одна вещь в багаже

ЭТАПЫ ИГРЫ:
1. Все игроки получают свои карточки
2. Обсуждение - каждый рассказывает о себе
3. Голосование за исключение
4. Исключенный раскрывает свою карточку
5. Игра продолжается, пока в бункере не останутся только "достойные"

ЦЕЛЬ ИГРЫ:
Убедить других, что именно вы должны попасть в бункер!
"""


class BunkerRoom:
    def __init__(self, room_id, room_name, creator_id, creator_name, max_players, bunker_capacity):
        self.room_id = room_id
        self.room_name = room_name
        self.creator_id = creator_id
        self.creator_name = creator_name
        self.max_players = max_players
        self.bunker_capacity = bunker_capacity
        self.players = []
        self.player_cards = {}
        self.status = "waiting"
        self.created_at = datetime.now().strftime("%H:%M")
        self.game = None
        self.alive = []
        self.excluded = []
        
        self.players.append({"id": creator_id, "name": creator_name})
        
    def add_player(self, player_id, player_name):
        if len(self.players) >= self.max_players:
            return False, "Комната заполнена"
        
        if player_id in [p["id"] for p in self.players]:
            return False, "Вы уже в этой комнате"
        
        self.players.append({"id": player_id, "name": player_name})
        return True, f"Игрок {player_name} присоединился"
    
    def remove_player(self, player_id):
        self.players = [p for p in self.players if p["id"] != player_id]
        
    def get_player_count(self):
        return len(self.players)
    
    def can_start(self):
        return self.get_player_count() >= 3 and self.get_player_count() > self.bunker_capacity
    
    def get_room_info(self):
        info = f"КОМНАТА: {self.room_name} (ID: {self.room_id})\n"
        info += f"Создатель: {self.creator_name}\n"
        info += f"Всего игроков: {self.get_player_count()}/{self.max_players}\n"
        info += f"Мест в бункере: {self.bunker_capacity}\n"
        info += f"Статус: {'Ожидание' if self.status == 'waiting' else 'Игра идет'}\n\n"
        info += "ИГРОКИ:\n"
        for i, player in enumerate(self.players, 1):
            info += f"{i}. {player['name']}\n"
        return info
    
    def generate_player_card(self, player_id):
        import random
        
        card = {
            "sex": random.choice(bunker_sex),
            "age": random.choice(bunker_age),
            "profession": random.choice(bunker_professions),
            "health": random.choice(bunker_health),
            "psycho": random.choice(bunker_psycho),
            "hobby": random.choice(bunker_hobbies),
            "item": random.choice(bunker_items),
            "extra": random.choice(bunker_extra)
        }
        
        self.player_cards[player_id] = card
        return card
    
    def start_game(self):
        import random
        
        self.status = "playing"
        self.alive = [p["id"] for p in self.players]
        self.excluded = []
        
        for player in self.players:
            self.generate_player_card(player["id"])
        
        return True
    
    def get_card_text(self, player_id):
        card = self.player_cards.get(player_id)
        if not card:
            return "Карточка не найдена"
        
        text = f"ВАША КАРТОЧКА:\n\n"
        text += f"• Пол: {card['sex']}\n"
        text += f"• Возраст: {card['age']}\n"
        text += f"• Профессия: {card['profession']}\n"
        text += f"• Здоровье: {card['health']}\n"
        text += f"• Психотип: {card['psycho']}\n"
        text += f"• Хобби: {card['hobby']}\n"
        text += f"• Багаж: {card['item']}\n"
        text += f"• Дополнительно: {card['extra']}\n"
        
        return text
    
    def exclude_player(self, player_id):
        if player_id in self.alive:
            self.alive.remove(player_id)
            self.excluded.append(player_id)
            return True
        return False
    
    def get_game_status(self):
        status = f"БУНКЕР\n\n"
        status += f"Мест в бункере: {self.bunker_capacity}\n"
        status += f"Осталось игроков: {len(self.alive)}\n"
        status += f"Исключено: {len(self.excluded)}\n\n"
        status += "ОСТАВШИЕСЯ ИГРОКИ:\n"
        
        for player in self.players:
            name = player["name"]
            player_id = player["id"]
            if player_id in self.alive:
                status += f"• {name}\n"
        
        if self.excluded:
            status += "\nИСКЛЮЧЕННЫЕ:\n"
            for player_id in self.excluded:
                for player in self.players:
                    if player["id"] == player_id:
                        status += f"• {player['name']}\n"
        
        return status
    
    def is_game_over(self):
        return len(self.alive) <= self.bunker_capacity


# ==================== ФУНКЦИЯ ДЛЯ РАССЫЛКИ ====================


async def send_broadcast(bot, user_ids, text, sender_name, sender_role, exclude_self=None):
    """
    Универсальная функция для рассылки сообщений
    """
    
    success_count = 0
    fail_count = 0
    failed_users = []
    
    if sender_role == "teacher":
        role_text = "учителя"
    elif sender_role == "admin":
        role_text = "администратора"
    else:
        role_text = "ученика"
    
    for user_id in user_ids:
        if exclude_self and user_id == exclude_self:
            continue
        
        try:
            await bot.send_message(
                user_id,
                f"ОБЪЯВЛЕНИЕ от {sender_name} ({role_text})\n\n"
                f"{text}\n\n"
                f"———————————————\n"
                f"Это сообщение отправлено всем пользователям бота"
            )
            success_count += 1
            await asyncio.sleep(0.05)
            
        except Exception as e:
            fail_count += 1
            failed_users.append(user_id)
            print(f"Не удалось отправить сообщение пользователю {user_id}: {e}")
    
    return success_count, fail_count, failed_users


#________________________________ГЛАВНОЕ МЕНЮ___________________________________________________


async def show_main_menu(message: Message, user_info=None):
    """Показывает главное меню"""
    
    welcome_text = "Привет! Что бы ты хотел узнать?"
    if user_info:
        first_name = user_info.get("first_name", "")
        welcome_text = f"Привет, {first_name}! Что бы ты хотел узнать?"
    
    keyboard_buttons = [
        [InlineKeyboardButton(text="расписание уроков", callback_data="schedule"), 
         InlineKeyboardButton(text="расписание уборки", callback_data="cleaning_schedule")],
        [InlineKeyboardButton(text="важная информация", callback_data="important_info")],
        [InlineKeyboardButton(text="панель ученика", callback_data="4"),
         InlineKeyboardButton(text="панель учителя", callback_data="5")],
        [InlineKeyboardButton(text="мой профиль", callback_data="profile")],
        [InlineKeyboardButton(text="ПАНЕЛЬ АДМИНИСТРАТОРА", callback_data="admin_panel")]
    ]
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    
    await message.answer(
        welcome_text,
        reply_markup=keyboard
    )


#________________________________КОМАНДА START___________________________________________________


@dp.message(Command("start"))
async def command_start_handler(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    username = message.from_user.username
    
    print(f"Новый запуск: пользователь {user_id} (@{username})")
    
    log_user_action(user_id, "Запустил бота")
    
    user_info = get_user_info(user_id)
    
    if user_info and user_info.get("first_name") and user_info.get("last_name"):
        print(f"Пользователь уже зарегистрирован: {user_info.get('first_name')} {user_info.get('last_name')}")
        await show_main_menu(message, user_info)
    else:
        print(f"Начата регистрация нового пользователя {user_id}")
        await state.set_state(Registration.waiting_for_first_name)
        await message.answer(
            "Добро пожаловать! Для начала работы нужно зарегистрироваться.\n\n"
            "Введите ваше ИМЯ:"
        )


# ==================== РЕГИСТРАЦИЯ ====================


@dp.message(Registration.waiting_for_first_name)
async def process_first_name(message: Message, state: FSMContext):
    first_name = message.text.strip()
    
    if len(first_name) < 2 or len(first_name) > 30:
        await message.answer("Имя должно быть от 2 до 30 символов. Попробуйте снова:")
        return
    
    await state.update_data(first_name=first_name)
    await state.set_state(Registration.waiting_for_last_name)
    await message.answer("Теперь введите вашу ФАМИЛИЮ:")


@dp.message(Registration.waiting_for_last_name)
async def process_last_name(message: Message, state: FSMContext):
    last_name = message.text.strip()
    
    if len(last_name) < 2 or len(last_name) > 30:
        await message.answer("Фамилия должна быть от 2 до 30 символов. Попробуйте снова:")
        return
    
    await state.update_data(last_name=last_name)
    
    data = await state.get_data()
    first_name = data.get("first_name")
    
    role_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Ученик", callback_data="register_student")],
        [InlineKeyboardButton(text="Учитель", callback_data="register_teacher")]
    ])
    
    await message.answer(
        f"Спасибо, {first_name} {last_name}!\n\n"
        f"Кем вы являетесь?",
        reply_markup=role_keyboard
    )
    await state.set_state(Registration.waiting_for_role)


@dp.callback_query(lambda c: c.data in ["register_student", "register_teacher"])
async def process_role_selection(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    user_id = callback.from_user.id
    username = callback.from_user.username
    
    data = await state.get_data()
    first_name = data.get("first_name")
    last_name = data.get("last_name")
    
    role = "student" if callback.data == "register_student" else "teacher"
    role_text = "ученик" if role == "student" else "учитель"
    
    save_user(
        user_id=user_id,
        username=username,
        full_name=f"{first_name} {last_name}",
        role=role,
        first_name=first_name,
        last_name=last_name
    )
    
    update_user_role(user_id, role)
    
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    log_user_action(user_id, f"Зарегистрировался как {role_text}")
    
    await state.clear()
    
    user_info = {
        "first_name": first_name,
        "last_name": last_name,
        "role": role
    }
    
    print(f"Новый пользователь зарегистрирован: {first_name} {last_name} (ID: {user_id}, роль: {role})")
    
    await callback.message.answer(
        f"Регистрация завершена!\n"
        f"Вы зарегистрированы как {role_text}: {first_name} {last_name}"
    )
    
    await show_main_menu(callback.message, user_info)


# ==================== ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ ====================


@dp.callback_query(lambda c: c.data == "profile")
async def process_profile(callback: CallbackQuery):
    await callback.answer()
    
    user_id = callback.from_user.id
    user_info = get_user_info(user_id)
    
    if not user_info:
        await callback.message.answer("Информация о профиле не найдена. Нажмите /start для регистрации.")
        return
    
    log_user_action(user_id, "Просмотрел профиль")
    
    await show_profile_menu(callback.message, user_id)


async def show_profile_menu(message: Message, user_id):
    """Показывает меню профиля"""
    user_info = get_user_info(user_id)
    
    if not user_info:
        await message.answer("Информация о профиле не найдена.")
        return
    
    role_text = "ученик" if user_info.get("role") == "student" else "учитель" if user_info.get("role") == "teacher" else "администратор" if user_info.get("role") == "admin" else "пользователь"
    
    profile_text = (
        f"ПРОФИЛЬ ПОЛЬЗОВАТЕЛЯ\n\n"
        f"Имя: {user_info.get('first_name', 'Не указано')}\n"
        f"Фамилия: {user_info.get('last_name', 'Не указано')}\n"
        f"Роль: {role_text}\n"
        f"ID: {user_id}\n"
        f"Зарегистрирован: {user_info.get('first_seen', 'Неизвестно')}\n"
        f"Последний визит: {user_info.get('last_seen', 'Неизвестно')}"
    )
    
    profile_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Изменить имя", callback_data="edit_first_name")],
        [InlineKeyboardButton(text="Изменить фамилию", callback_data="edit_last_name")],
        [InlineKeyboardButton(text="Мои действия", callback_data="my_actions")],
        [InlineKeyboardButton(text="Назад в меню", callback_data="back_to_main")]
    ])
    
    await message.answer(
        profile_text,
        reply_markup=profile_keyboard
    )


@dp.callback_query(lambda c: c.data == "my_actions")
async def process_my_actions(callback: CallbackQuery):
    await callback.answer()
    
    user_id = callback.from_user.id
    user_info = get_user_info(user_id)
    
    if not user_info or "actions" not in user_info or not user_info["actions"]:
        await callback.message.answer("У вас пока нет действий.")
        await show_profile_menu(callback.message, user_id)
        return
    
    actions_text = "ВАШИ ПОСЛЕДНИЕ ДЕЙСТВИЯ:\n\n"
    for i, action in enumerate(reversed(user_info["actions"][-10:]), 1):
        actions_text += f"{i}. {action['time']} - {action['action']}\n"
    
    actions_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад к профилю", callback_data="profile")]
    ])
    
    await callback.message.answer(actions_text, reply_markup=actions_keyboard)


# ==================== РЕДАКТИРОВАНИЕ ПРОФИЛЯ ====================


@dp.callback_query(lambda c: c.data == "edit_first_name")
async def process_edit_first_name(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(EditProfile.waiting_for_new_first_name)
    await callback.message.answer(
        "Введите новое ИМЯ:"
    )


@dp.message(EditProfile.waiting_for_new_first_name)
async def process_new_first_name(message: Message, state: FSMContext):
    new_first_name = message.text.strip()
    
    if len(new_first_name) < 2 or len(new_first_name) > 30:
        await message.answer("Имя должно быть от 2 до 30 символов. Попробуйте снова:")
        return
    
    user_id = message.from_user.id
    update_user_info(user_id, first_name=new_first_name)
    
    log_user_action(user_id, f"Изменил имя на {new_first_name}")
    
    await state.clear()
    await message.answer(f"Имя успешно изменено на {new_first_name}!")
    await show_profile_menu(message, user_id)


@dp.callback_query(lambda c: c.data == "edit_last_name")
async def process_edit_last_name(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(EditProfile.waiting_for_new_last_name)
    await callback.message.answer(
        "Введите новую ФАМИЛИЮ:"
    )


@dp.message(EditProfile.waiting_for_new_last_name)
async def process_new_last_name(message: Message, state: FSMContext):
    new_last_name = message.text.strip()
    
    if len(new_last_name) < 2 or len(new_last_name) > 30:
        await message.answer("Фамилия должна быть от 2 до 30 символов. Попробуйте снова:")
        return
    
    user_id = message.from_user.id
    update_user_info(user_id, last_name=new_last_name)
    
    log_user_action(user_id, f"Изменил фамилию на {new_last_name}")
    
    await state.clear()
    await message.answer(f"Фамилия успешно изменена на {new_last_name}!")
    await show_profile_menu(message, user_id)


@dp.callback_query(lambda c: c.data == "back_to_main")
async def process_back_to_main(callback: CallbackQuery):
    await callback.answer()
    user_info = get_user_info(callback.from_user.id)
    await show_main_menu(callback.message, user_info)


# ==================== ПАНЕЛЬ АДМИНИСТРАТОРА ====================


@dp.callback_query(lambda c: c.data == "admin_panel")
async def process_admin_panel_button(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    user_id = callback.from_user.id
    user_info = get_user_info(user_id)
    
    if not user_info:
        await callback.message.answer("Сначала нужно зарегистрироваться! Нажмите /start")
        return
    
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    if user_id in ADMIN_IDS:
        await callback.message.answer(f"{user_info.get('first_name')}, добро пожаловать в панель администратора!")
        log_user_action(user_id, "Вошел в панель администратора")
        await show_admin_panel(callback.message, user_info)
    else:
        await state.set_state(AdminAuth.waiting_password)
        await callback.message.answer("Введите пароль для доступа к панели администратора:")


@dp.message(AdminAuth.waiting_password)
async def process_admin_password(message: Message, state: FSMContext):
    global ADMIN_PASSWORD
    config = load_config()
    current_admin_password = config.get("admin_password", "admin123")
    
    if message.text == current_admin_password:
        user_id = message.from_user.id
        user_info = get_user_info(user_id)
        
        if not user_info:
            await message.answer("Сначала нужно зарегистрироваться! Нажмите /start")
            await state.clear()
            return
        
        update_user_role(user_id, "admin")
        
        global ADMIN_IDS
        ADMIN_IDS = set(get_admins())
        
        log_user_action(user_id, "Вошел в панель администратора")
        
        await state.clear()
        await message.answer(f"Пароль верный! Добро пожаловать в панель администратора, {user_info.get('first_name')}.")
        await show_admin_panel(message, user_info)
    else:
        await message.answer("Неверный пароль. Попробуйте снова или нажмите /start")


async def show_admin_panel(message: Message, user_info=None):
    """Показывает панель администратора"""
    first_name = user_info.get("first_name", "") if user_info else ""
    
    admin_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Статистика", callback_data="admin_stats")],
        [InlineKeyboardButton(text="Список учеников", callback_data="admin_students")],
        [InlineKeyboardButton(text="Список учителей", callback_data="admin_teachers")],
        [InlineKeyboardButton(text="Список администраторов", callback_data="admin_admins")],
        [InlineKeyboardButton(text="Все пользователи", callback_data="admin_all_users")],
        [InlineKeyboardButton(text="Объявление всем", callback_data="admin_announcement")],
        [InlineKeyboardButton(text="Важная информация (добавить)", callback_data="admin_add_info")],
        [InlineKeyboardButton(text="Важная информация (редактировать)", callback_data="admin_edit_info")],
        [InlineKeyboardButton(text="Важная информация (удалить)", callback_data="admin_delete_info")],
        [InlineKeyboardButton(text="Расписание уборки (редактировать)", callback_data="admin_edit_cleaning")],
        [InlineKeyboardButton(text="Изменить пароль ученика", callback_data="admin_change_student_pass")],
        [InlineKeyboardButton(text="Изменить пароль учителя", callback_data="admin_change_teacher_pass")],
        [InlineKeyboardButton(text="Изменить пароль администратора", callback_data="admin_change_admin_pass")],
        [InlineKeyboardButton(text="Поиск пользователя", callback_data="admin_search")],
        [InlineKeyboardButton(text="Изменить роль", callback_data="admin_change_role")],
        [InlineKeyboardButton(text="Выйти из панели", callback_data="admin_logout")]
    ])
    
    await message.answer(
        f"ПАНЕЛЬ АДМИНИСТРАТОРА\n"
        f"Добро пожаловать, {first_name}!\n"
        f"Выберите действие:",
        reply_markup=admin_keyboard
    )


# ==================== ФУНКЦИИ АДМИНИСТРАТОРА ====================


@dp.callback_query(lambda c: c.data == "admin_stats")
async def process_admin_stats(callback: CallbackQuery):
    await callback.answer()
    
    data = load_users()
    total_users = len(data.get("users", []))
    total_students = len(data.get("students", []))
    total_teachers = len(data.get("teachers", []))
    total_admins = len(data.get("admins", []))
    
    today = datetime.now().strftime("%d.%m.%Y")
    active_today = 0
    for user in data.get("users", []):
        if user.get("last_seen", "").startswith(today):
            active_today += 1
    
    stats_text = (
        f"СТАТИСТИКА БОТА\n\n"
        f"Всего пользователей: {total_users}\n"
        f"Учеников: {total_students}\n"
        f"Учителей: {total_teachers}\n"
        f"Администраторов: {total_admins}\n"
        f"Активных сегодня: {active_today}"
    )
    
    await callback.message.answer(stats_text)
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "admin_students")
async def process_admin_students(callback: CallbackQuery):
    await callback.answer()
    
    students_list = get_students()
    
    if len(students_list) == 0:
        await callback.message.answer("Список учеников пуст")
    else:
        students_info = "СПИСОК УЧЕНИКОВ:\n\n"
        for i, user_id in enumerate(students_list, 1):
            user_info = get_user_info(user_id)
            if user_info:
                full_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip()
                last_seen = user_info.get('last_seen', 'Неизвестно')
                students_info += f"{i}. {full_name}\n   ID: {user_id}\n   Последний визит: {last_seen}\n\n"
            else:
                students_info += f"{i}. ID: {user_id}\n\n"
        
        if len(students_info) > 4000:
            for chunk in [students_info[i:i+4000] for i in range(0, len(students_info), 4000)]:
                await callback.message.answer(chunk)
        else:
            await callback.message.answer(students_info)
    
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "admin_teachers")
async def process_admin_teachers(callback: CallbackQuery):
    await callback.answer()
    
    teachers_list = get_teachers()
    
    if len(teachers_list) == 0:
        await callback.message.answer("Список учителей пуст")
    else:
        teachers_info = "СПИСОК УЧИТЕЛЕЙ:\n\n"
        for i, user_id in enumerate(teachers_list, 1):
            user_info = get_user_info(user_id)
            if user_info:
                full_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip()
                last_seen = user_info.get('last_seen', 'Неизвестно')
                teachers_info += f"{i}. {full_name}\n   ID: {user_id}\n   Последний визит: {last_seen}\n\n"
            else:
                teachers_info += f"{i}. ID: {user_id}\n\n"
        
        if len(teachers_info) > 4000:
            for chunk in [teachers_info[i:i+4000] for i in range(0, len(teachers_info), 4000)]:
                await callback.message.answer(chunk)
        else:
            await callback.message.answer(teachers_info)
    
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "admin_admins")
async def process_admin_admins(callback: CallbackQuery):
    await callback.answer()
    
    admins_list = get_admins()
    
    if len(admins_list) == 0:
        await callback.message.answer("Список администраторов пуст")
    else:
        admins_info = "СПИСОК АДМИНИСТРАТОРОВ:\n\n"
        for i, user_id in enumerate(admins_list, 1):
            user_info = get_user_info(user_id)
            if user_info:
                full_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip()
                last_seen = user_info.get('last_seen', 'Неизвестно')
                admins_info += f"{i}. {full_name}\n   ID: {user_id}\n   Последний визит: {last_seen}\n\n"
            else:
                admins_info += f"{i}. ID: {user_id}\n\n"
        
        if len(admins_info) > 4000:
            for chunk in [admins_info[i:i+4000] for i in range(0, len(admins_info), 4000)]:
                await callback.message.answer(chunk)
        else:
            await callback.message.answer(admins_info)
    
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "admin_all_users")
async def process_admin_all_users(callback: CallbackQuery):
    await callback.answer()
    
    all_users = get_all_users_detailed()
    
    if len(all_users) == 0:
        await callback.message.answer("Нет зарегистрированных пользователей")
    else:
        users_info = "ВСЕ ПОЛЬЗОВАТЕЛИ:\n\n"
        for i, user in enumerate(all_users, 1):
            role_text = "ученик" if user.get("role") == "student" else "учитель" if user.get("role") == "teacher" else "админ" if user.get("role") == "admin" else "пользователь"
            full_name = f"{user.get('first_name', '')} {user.get('last_name', '')}".strip()
            users_info += f"{i}. {full_name}\n   Роль: {role_text}\n   ID: {user.get('id')}\n   Последний визит: {user.get('last_seen', 'Неизвестно')}\n\n"
        
        if len(users_info) > 4000:
            for chunk in [users_info[i:i+4000] for i in range(0, len(users_info), 4000)]:
                await callback.message.answer(chunk)
        else:
            await callback.message.answer(users_info)
    
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "admin_search")
async def process_admin_search_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(ChangeUserRole.waiting_for_user_id)
    await callback.message.answer(
        "Введите ID пользователя для поиска:"
    )


@dp.message(ChangeUserRole.waiting_for_user_id)
async def process_admin_search_user(message: Message, state: FSMContext):
    try:
        user_id = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите корректный числовой ID")
        return
    
    user_info = get_user_info(user_id)
    
    if not user_info:
        await message.answer(f"Пользователь с ID {user_id} не найден")
        await state.clear()
        user_info_admin = get_user_info(message.from_user.id)
        await show_admin_panel(message, user_info_admin)
        return
    
    role_text = "ученик" if user_info.get("role") == "student" else "учитель" if user_info.get("role") == "teacher" else "админ" if user_info.get("role") == "admin" else "пользователь"
    
    user_details = (
        f"ИНФОРМАЦИЯ О ПОЛЬЗОВАТЕЛЕ\n\n"
        f"Имя: {user_info.get('first_name', 'Не указано')}\n"
        f"Фамилия: {user_info.get('last_name', 'Не указано')}\n"
        f"Роль: {role_text}\n"
        f"ID: {user_id}\n"
        f"Username: @{user_info.get('username', 'Нет')}\n"
        f"Зарегистрирован: {user_info.get('first_seen', 'Неизвестно')}\n"
        f"Последний визит: {user_info.get('last_seen', 'Неизвестно')}"
    )
    
    if "actions" in user_info and user_info["actions"]:
        user_details += "\n\nПоследние действия:\n"
        for i, action in enumerate(reversed(user_info["actions"][-5:]), 1):
            user_details += f"{i}. {action['time']} - {action['action']}\n"
    
    action_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Изменить роль", callback_data=f"change_role_{user_id}")],
        [InlineKeyboardButton(text="Назад в панель", callback_data="admin_panel")]
    ])
    
    await state.update_data(search_user_id=user_id)
    await message.answer(user_details, reply_markup=action_keyboard)


@dp.callback_query(lambda c: c.data.startswith("change_role_"))
async def process_change_role_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    user_id = int(callback.data.replace("change_role_", ""))
    
    role_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Ученик", callback_data=f"set_role_student_{user_id}")],
        [InlineKeyboardButton(text="Учитель", callback_data=f"set_role_teacher_{user_id}")],
        [InlineKeyboardButton(text="Администратор", callback_data=f"set_role_admin_{user_id}")],
        [InlineKeyboardButton(text="Пользователь", callback_data=f"set_role_user_{user_id}")],
        [InlineKeyboardButton(text="Отмена", callback_data="admin_panel")]
    ])
    
    await callback.message.answer(
        f"Выберите новую роль для пользователя ID: {user_id}",
        reply_markup=role_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("set_role_"))
async def process_set_role(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    parts = callback.data.split("_")
    role = parts[2]
    user_id = int(parts[3])
    
    update_user_role(user_id, role)
    
    log_user_action(callback.from_user.id, f"Изменил роль пользователя {user_id} на {role}")
    
    role_text = "ученик" if role == "student" else "учитель" if role == "teacher" else "администратор" if role == "admin" else "пользователь"
    
    await callback.message.answer(f"Роль пользователя успешно изменена на {role_text}!")
    
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "admin_change_role")
async def process_admin_change_role(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(ChangeUserRole.waiting_for_user_id)
    await callback.message.answer(
        "Введите ID пользователя, которому хотите изменить роль:"
    )


@dp.callback_query(lambda c: c.data == "admin_announcement")
async def process_admin_announcement_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    await state.set_state(AdminAnnouncement.waiting_for_announcement)
    await callback.message.answer(
        "Отправка сообщения ВСЕМ пользователям бота\n\n"
        "Введите текст объявления:\n"
        "(или отправьте /cancel для отмены)"
    )


@dp.message(AdminAnnouncement.waiting_for_announcement)
async def process_admin_announcement_send(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Отправка объявления отменена.")
        user_info = get_user_info(message.from_user.id)
        await show_admin_panel(message, user_info)
        return
    
    announcement_text = message.text
    user_info = get_user_info(message.from_user.id)
    sender_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip() or "Администратор"
    
    all_users = get_all_users()
    
    if len(all_users) == 0:
        await message.answer("Нет пользователей для рассылки!")
        await state.clear()
        user_info = get_user_info(message.from_user.id)
        await show_admin_panel(message, user_info)
        return
    
    status_msg = await message.answer(
        f"Начинаю рассылку...\n"
        f"Всего получателей: {len(all_users)}"
    )
    
    log_user_action(message.from_user.id, f"Отправил объявление всем пользователям")
    
    success_count, fail_count, failed_users = await send_broadcast(
        bot=message.bot,
        user_ids=all_users,
        text=announcement_text,
        sender_name=sender_name,
        sender_role="admin",
        exclude_self=message.from_user.id
    )
    
    await status_msg.delete()
    
    report = (
        f"Рассылка завершена!\n\n"
        f"Статистика:\n"
        f"• Успешно: {success_count}\n"
        f"• Ошибок: {fail_count}\n"
        f"• Всего: {len(all_users)}\n"
        f"• Пропущено (вы): 1\n\n"
        f"Текст:\n{announcement_text}"
    )
    
    if fail_count > 0:
        report += f"\n\nОшибки отправки:\n"
        for uid in failed_users[:5]:
            user_info_failed = get_user_info(uid)
            if user_info_failed:
                name = f"{user_info_failed.get('first_name', '')} {user_info_failed.get('last_name', '')}".strip()
                report += f"• {name} (ID: {uid})\n"
            else:
                report += f"• ID: {uid}\n"
        if len(failed_users) > 5:
            report += f"• ... и еще {len(failed_users) - 5}"
    
    await message.answer(report)
    
    await state.clear()
    user_info = get_user_info(message.from_user.id)
    await show_admin_panel(message, user_info)


# ==================== ФУНКЦИИ ДЛЯ ИЗМЕНЕНИЯ ПАРОЛЕЙ ====================

@dp.callback_query(lambda c: c.data == "admin_change_student_pass")
async def process_change_student_pass_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(change_role="student")
    await state.set_state(ChangePassword.waiting_for_new_password)
    await callback.message.answer(
        "Введите новый пароль для УЧЕНИКОВ:"
    )


@dp.callback_query(lambda c: c.data == "admin_change_teacher_pass")
async def process_change_teacher_pass_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(change_role="teacher")
    await state.set_state(ChangePassword.waiting_for_new_password)
    await callback.message.answer(
        "Введите новый пароль для УЧИТЕЛЕЙ:"
    )


@dp.callback_query(lambda c: c.data == "admin_change_admin_pass")
async def process_change_admin_pass_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.update_data(change_role="admin")
    await state.set_state(ChangePassword.waiting_for_new_password)
    await callback.message.answer(
        "Введите новый пароль для АДМИНИСТРАТОРОВ:"
    )


@dp.message(ChangePassword.waiting_for_new_password)
async def process_change_password(message: Message, state: FSMContext):
    new_password = message.text.strip()
    
    if len(new_password) < 3 or len(new_password) > 20:
        await message.answer("Пароль должен быть от 3 до 20 символов. Попробуйте снова:")
        return
    
    data = await state.get_data()
    role = data.get("change_role")
    
    config = update_password(role, new_password)
    
    global STUDENT_PASSWORD, TEACHER_PASSWORD, ADMIN_PASSWORD
    if role == "student":
        STUDENT_PASSWORD = new_password
        role_text = "учеников"
    elif role == "teacher":
        TEACHER_PASSWORD = new_password
        role_text = "учителей"
    elif role == "admin":
        ADMIN_PASSWORD = new_password
        role_text = "администраторов"
    
    log_user_action(message.from_user.id, f"Изменил пароль для {role_text}")
    
    await message.answer(f"Пароль для {role_text} успешно изменен на: {new_password}")
    
    await state.clear()
    user_info = get_user_info(message.from_user.id)
    await show_admin_panel(message, user_info)


# ==================== ФУНКЦИИ ДЛЯ РЕДАКТИРОВАНИЯ РАСПИСАНИЯ УБОРКИ ====================

@dp.callback_query(lambda c: c.data == "admin_edit_cleaning")
async def process_edit_cleaning_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    schedule = load_cleaning_schedule()
    
    days_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Понедельник", callback_data="edit_cleaning_Понедельник")],
        [InlineKeyboardButton(text="Вторник", callback_data="edit_cleaning_Вторник")],
        [InlineKeyboardButton(text="Среда", callback_data="edit_cleaning_Среда")],
        [InlineKeyboardButton(text="Четверг", callback_data="edit_cleaning_Четверг")],
        [InlineKeyboardButton(text="Пятница", callback_data="edit_cleaning_Пятница")],
        [InlineKeyboardButton(text="Суббота", callback_data="edit_cleaning_Суббота")],
        [InlineKeyboardButton(text="Воскресенье", callback_data="edit_cleaning_Воскресенье")],
        [InlineKeyboardButton(text="Отмена", callback_data="admin_panel")]
    ])
    
    schedule_text = "ТЕКУЩЕЕ РАСПИСАНИЕ УБОРКИ:\n\n"
    for day, duty in schedule.items():
        schedule_text += f"• {day}: {duty}\n"
    
    await callback.message.answer(
        schedule_text + "\nВыберите день для редактирования:",
        reply_markup=days_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("edit_cleaning_"))
async def process_edit_cleaning_day(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    day = callback.data.replace("edit_cleaning_", "")
    
    await state.update_data(cleaning_day=day)
    await state.set_state(EditCleaningSchedule.waiting_for_new_text)
    
    schedule = load_cleaning_schedule()
    current_text = schedule.get(day, "Нет данных")
    
    await callback.message.answer(
        f"Редактирование: {day}\n\n"
        f"Текущее значение: {current_text}\n\n"
        f"Введите новый текст для этого дня:"
    )


@dp.message(EditCleaningSchedule.waiting_for_new_text)
async def process_edit_cleaning_save(message: Message, state: FSMContext):
    new_text = message.text.strip()
    
    if len(new_text) < 3:
        await message.answer("Текст должен быть длиннее. Попробуйте снова:")
        return
    
    data = await state.get_data()
    day = data.get("cleaning_day")
    
    update_cleaning_day(day, new_text)
    
    log_user_action(message.from_user.id, f"Изменил расписание уборки для {day}")
    
    await message.answer(f"Расписание для {day} успешно обновлено!")
    
    await state.clear()
    user_info = get_user_info(message.from_user.id)
    await show_admin_panel(message, user_info)


# ==================== РАСПИСАНИЕ УБОРКИ (ДЛЯ ВСЕХ ПОЛЬЗОВАТЕЛЕЙ) ====================

@dp.callback_query(lambda c: c.data == "cleaning_schedule")
async def process_cleaning_schedule(callback: CallbackQuery):
    await callback.answer()
    
    schedule = load_cleaning_schedule()
    
    schedule_text = "РАСПИСАНИЕ УБОРКИ:\n\n"
    for day, duty in schedule.items():
        schedule_text += f"• {day}: {duty}\n"
    
    back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад в меню", callback_data="back_to_main")]
    ])
    
    await callback.message.answer(schedule_text, reply_markup=back_keyboard)


# Выход из панели администратора
@dp.callback_query(lambda c: c.data == "admin_logout")
async def process_admin_logout(callback: CallbackQuery):
    await callback.answer()
    
    log_user_action(callback.from_user.id, "Вышел из панели администратора")
    
    await callback.message.answer("Вы вышли из панели администратора.")
    user_info = get_user_info(callback.from_user.id)
    await show_main_menu(callback.message, user_info)


#________________________________ПАНЕЛЬ УЧЕНИКА_________________________________________________


@dp.callback_query(lambda c: c.data == "4")
async def process_student_button(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    user_id = callback.from_user.id
    user_info = get_user_info(user_id)
    
    if not user_info:
        await callback.message.answer("Сначала нужно зарегистрироваться! Нажмите /start")
        return
    
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    if user_id in STUDENT_IDS:
        await callback.message.answer(f"{user_info.get('first_name')}, вы уже в панели ученика!")
        log_user_action(user_id, "Вошел в панель ученика")
        await show_student_panel(callback.message, user_info)
    else:
        await state.set_state(StudentAuth.waiting_password)
        await callback.message.answer("Введите пароль для доступа к панели ученика:")


@dp.message(StudentAuth.waiting_password)
async def process_student_password(message: Message, state: FSMContext):
    config = load_config()
    current_student_password = config.get("student_password", "123")
    
    if message.text == current_student_password:
        user_id = message.from_user.id
        user_info = get_user_info(user_id)
        
        if not user_info:
            await message.answer("Сначала нужно зарегистрироваться! Нажмите /start")
            await state.clear()
            return
        
        update_user_role(user_id, "student")
        
        global STUDENT_IDS
        STUDENT_IDS = set(get_students())
        
        log_user_action(user_id, "Вошел в панель ученика")
        
        await state.clear()
        await message.answer(f"Пароль верный! Добро пожаловать в панель ученика, {user_info.get('first_name')}.")
        await show_student_panel(message, user_info)
    else:
        await message.answer("Неверный пароль. Попробуйте снова или нажмите /start")


async def show_student_panel(message: Message, user_info=None):
    first_name = user_info.get("first_name", "") if user_info else ""
    
    student_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="гдз по русскому", callback_data="gdz_russian"), 
         InlineKeyboardButton(text="гдз по истории", callback_data="gdz_history")],
        [InlineKeyboardButton(text="гдз по алгебре", callback_data="gdz_algebra"),
         InlineKeyboardButton(text="гдз по геометрии", callback_data="gdz_geometry")],
        [InlineKeyboardButton(text="гдз по физике", callback_data="gdz_physics"),
         InlineKeyboardButton(text="гдз по географии", callback_data="gdz_geography")],
        [InlineKeyboardButton(text="гдз по англ", callback_data="gdz_english"),
         InlineKeyboardButton(text="гдз по литературе", callback_data="gdz_literature")],
        [InlineKeyboardButton(text="Мини-игры", callback_data="games_menu")],
        [InlineKeyboardButton(text="сообщение всем участникам чата", callback_data="student_announcement")],
        [InlineKeyboardButton(text="выйти из панели ученика", callback_data="student_logout")]
    ])
    
    await message.answer(
        f"Панель ученика\n"
        f"Добро пожаловать, {first_name}!\n"
        f"Выберите действие:",
        reply_markup=student_keyboard
    )


# ==================== МЕНЮ МИНИ-ИГР ====================

@dp.callback_query(lambda c: c.data == "games_menu")
async def process_games_menu(callback: CallbackQuery):
    await callback.answer()
    
    games_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Случайный факт", callback_data="game_fact")],
        [InlineKeyboardButton(text="Математическая викторина", callback_data="game_math")],
        [InlineKeyboardButton(text="Угадай число", callback_data="game_guess")],
        [InlineKeyboardButton(text="Мафия - комнаты", callback_data="mafia_rooms_list")],
        [InlineKeyboardButton(text="Бункер - комнаты", callback_data="bunker_rooms_list")],
        [InlineKeyboardButton(text="Назад в панель ученика", callback_data="back_to_student_panel")]
    ])
    
    await callback.message.answer(
        "ВЫБЕРИТЕ ИГРУ\n\n"
        "Во что хотите поиграть?",
        reply_markup=games_keyboard
    )


# ==================== ИГРА 1: СЛУЧАЙНЫЙ ФАКТ ====================

@dp.callback_query(lambda c: c.data == "game_fact")
async def process_game_fact(callback: CallbackQuery):
    await callback.answer()
    
    fact = random.choice(random_facts)
    
    log_user_action(callback.from_user.id, "Прочитал случайный факт")
    
    games_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Еще факт", callback_data="game_fact")],
        [InlineKeyboardButton(text="В меню игр", callback_data="games_menu")],
        [InlineKeyboardButton(text="В панель ученика", callback_data="back_to_student_panel")]
    ])
    
    await callback.message.answer(
        fact,
        reply_markup=games_keyboard
    )


# ==================== ИГРА 2: МАТЕМАТИЧЕСКАЯ ВИКТОРИНА ====================

@dp.callback_query(lambda c: c.data == "game_math")
async def process_game_math(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    problem, answer = generate_math_problem()
    
    await state.update_data(math_answer=answer, math_attempts=0)
    await state.set_state(MathQuizGame.waiting_for_answer)
    
    await callback.message.answer(
        f"МАТЕМАТИЧЕСКАЯ ВИКТОРИНА\n\n"
        f"Решите пример:\n"
        f"{problem}\n\n"
        f"Введите ваш ответ числом:"
    )


@dp.message(MathQuizGame.waiting_for_answer)
async def process_math_answer(message: Message, state: FSMContext):
    try:
        user_answer = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число!")
        return
    
    data = await state.get_data()
    correct_answer = data.get("math_answer")
    attempts = data.get("math_attempts", 0) + 1
    
    if user_answer == correct_answer:
        await state.clear()
        
        result_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Еще пример", callback_data="game_math")],
            [InlineKeyboardButton(text="В меню игр", callback_data="games_menu")],
            [InlineKeyboardButton(text="В панель ученика", callback_data="back_to_student_panel")]
        ])
        
        await message.answer(
            f"ПРАВИЛЬНО! Молодец!\n\n"
            f"Количество попыток: {attempts}",
            reply_markup=result_keyboard
        )
        log_user_action(message.from_user.id, "Решил математический пример")
    else:
        await state.update_data(math_attempts=attempts)
        
        if attempts >= 3:
            await state.clear()
            
            result_keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Попробовать снова", callback_data="game_math")],
                [InlineKeyboardButton(text="В меню игр", callback_data="games_menu")],
                [InlineKeyboardButton(text="В панель ученика", callback_data="back_to_student_panel")]
            ])
            
            await message.answer(
                f"К сожалению, правильный ответ: {correct_answer}\n\n"
                f"Попробуйте еще раз!",
                reply_markup=result_keyboard
            )
        else:
            await message.answer(
                f"Неправильно. Попробуйте еще раз.\n"
                f"Попытка {attempts} из 3"
            )


# ==================== ИГРА 3: УГАДАЙ ЧИСЛО ====================

@dp.callback_query(lambda c: c.data == "game_guess")
async def process_game_guess(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    secret_number = random.randint(1, 100)
    
    await state.update_data(secret_number=secret_number, guess_attempts=0)
    await state.set_state(GuessNumberGame.waiting_for_guess)
    
    await callback.message.answer(
        "УГАДАЙ ЧИСЛО\n\n"
        "Я загадал число от 1 до 100.\n"
        "Попробуй угадать!\n\n"
        "Введи свой вариант:"
    )


@dp.message(GuessNumberGame.waiting_for_guess)
async def process_guess_number(message: Message, state: FSMContext):
    try:
        user_guess = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число от 1 до 100!")
        return
    
    if user_guess < 1 or user_guess > 100:
        await message.answer("Число должно быть от 1 до 100!")
        return
    
    data = await state.get_data()
    secret = data.get("secret_number")
    attempts = data.get("guess_attempts", 0) + 1
    
    await state.update_data(guess_attempts=attempts)
    
    if user_guess == secret:
        await state.clear()
        
        result_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Сыграть еще", callback_data="game_guess")],
            [InlineKeyboardButton(text="В меню игр", callback_data="games_menu")],
            [InlineKeyboardButton(text="В панель ученика", callback_data="back_to_student_panel")]
        ])
        
        await message.answer(
            f"ПОЗДРАВЛЯЮ! Ты угадал число {secret}!\n\n"
            f"Количество попыток: {attempts}",
            reply_markup=result_keyboard
        )
        log_user_action(message.from_user.id, f"Угадал число за {attempts} попыток")
        
    elif user_guess < secret:
        await message.answer(f"Моё число БОЛЬШЕ, чем {user_guess}. Попробуй еще (попытка {attempts})")
    else:
        await message.answer(f"Моё число МЕНЬШЕ, чем {user_guess}. Попробуй еще (попытка {attempts})")


# ==================== ИГРА 4: МАФИЯ - КОМНАТЫ ====================

@dp.callback_query(lambda c: c.data == "mafia_rooms_list")
async def process_mafia_rooms_list(callback: CallbackQuery):
    await callback.answer()
    
    global mafia_rooms
    
    if not mafia_rooms:
        rooms_text = "НЕТ АКТИВНЫХ КОМНАТ\n\nСоздайте новую комнату!"
    else:
        rooms_text = "ДОСТУПНЫЕ КОМНАТЫ:\n\n"
        for room_id, room in mafia_rooms.items():
            if room.status == "waiting":
                rooms_text += f"ID: {room_id} | {room.room_name}\n"
                rooms_text += f"Создатель: {room.creator_name}\n"
                rooms_text += f"Игроков: {room.get_player_count()}/{room.max_players}\n"
                rooms_text += f"Режим: {room.get_mode_name()}\n"
                rooms_text += "-" * 20 + "\n"
    
    rooms_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Создать новую комнату", callback_data="mafia_create_room")],
        [InlineKeyboardButton(text="Присоединиться к комнате", callback_data="mafia_join_room")],
        [InlineKeyboardButton(text="Правила игры", callback_data="mafia_rules")],
        [InlineKeyboardButton(text="Назад в меню игр", callback_data="games_menu")]
    ])
    
    await callback.message.answer(
        rooms_text,
        reply_markup=rooms_keyboard
    )


@dp.callback_query(lambda c: c.data == "mafia_rules")
async def process_mafia_rules(callback: CallbackQuery):
    await callback.answer()
    
    rules_text = f"{mafia_rules_text}\n\n"
    rules_text += "РОЛИ:\n\n"
    
    for role_key, role_info in mafia_role_info.items():
        rules_text += f"{role_info['name']}: {role_info['description']}\n\n"
    
    back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад к комнатам", callback_data="mafia_rooms_list")]
    ])
    
    await callback.message.answer(
        rules_text,
        reply_markup=back_keyboard
    )


@dp.callback_query(lambda c: c.data == "mafia_create_room")
async def process_mafia_create_room_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    await state.set_state(CreateMafiaRoom.waiting_for_room_name)
    await callback.message.answer(
        "СОЗДАНИЕ КОМНАТЫ ДЛЯ МАФИИ\n\n"
        "Введите название комнаты:"
    )


@dp.message(CreateMafiaRoom.waiting_for_room_name)
async def process_mafia_create_room_name(message: Message, state: FSMContext):
    room_name = message.text.strip()
    
    if len(room_name) < 3 or len(room_name) > 30:
        await message.answer("Название должно быть от 3 до 30 символов. Попробуйте снова:")
        return
    
    await state.update_data(room_name=room_name)
    await state.set_state(CreateMafiaRoom.waiting_for_players_count)
    
    await message.answer(
        "Введите максимальное количество игроков (от 4 до 8):"
    )


@dp.message(CreateMafiaRoom.waiting_for_players_count)
async def process_mafia_create_players_count(message: Message, state: FSMContext):
    try:
        max_players = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число от 4 до 8:")
        return
    
    if max_players < 4 or max_players > 8:
        await message.answer("Количество игроков должно быть от 4 до 8. Попробуйте снова:")
        return
    
    await state.update_data(max_players=max_players)
    
    modes_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Классика (Мирные + Мафия)", callback_data="mafia_mode_1")],
        [InlineKeyboardButton(text="С доктором (Мирные + Мафия + Доктор)", callback_data="mafia_mode_2")],
        [InlineKeyboardButton(text="Полная ( + Проститутка)", callback_data="mafia_mode_3")]
    ])
    
    await state.set_state(CreateMafiaRoom.waiting_for_game_mode)
    await message.answer(
        "ВЫБЕРИТЕ РЕЖИМ ИГРЫ:\n\n"
        "1. Классика - только мирные и мафия (минимум 4 игрока)\n"
        "2. С доктором - мирные, мафия и доктор (минимум 5 игроков)\n"
        "3. Полная - мирные, мафия, доктор и проститутка (минимум 6 игроков)",
        reply_markup=modes_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("mafia_mode_"))
async def process_mafia_create_mode(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    game_mode = int(callback.data.replace("mafia_mode_", ""))
    
    data = await state.get_data()
    room_name = data.get("room_name")
    max_players = data.get("max_players")
    
    user_id = callback.from_user.id
    user_name = callback.from_user.full_name or callback.from_user.username or f"Игрок{user_id}"
    
    global mafia_rooms, mafia_room_counter
    
    room_id = mafia_room_counter
    mafia_room_counter += 1
    
    new_room = MafiaRoom(room_id, room_name, user_id, user_name, max_players, game_mode)
    mafia_rooms[room_id] = new_room
    
    await state.clear()
    
    room_info = new_room.get_room_info()
    
    mode_info = mafia_modes[game_mode]
    roles_explanation = "РОЛИ В ЭТОМ РЕЖИМЕ:\n"
    if "Мафия" in mode_info["roles"]:
        roles_explanation += f"\n{mafia_role_info['mafia']['name']}: {mafia_role_info['mafia']['description']}"
    if "Доктор" in mode_info["roles"]:
        roles_explanation += f"\n\n{mafia_role_info['doctor']['name']}: {mafia_role_info['doctor']['description']}"
    if "Проститутка" in mode_info["roles"]:
        roles_explanation += f"\n\n{mafia_role_info['prostitute']['name']}: {mafia_role_info['prostitute']['description']}"
    if "Мирные" in mode_info["roles"]:
        roles_explanation += f"\n\n{mafia_role_info['citizen']['name']}: {mafia_role_info['citizen']['description']}"
    
    room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Присоединиться к комнате", callback_data=f"mafia_join_{room_id}")],
        [InlineKeyboardButton(text="Начать игру", callback_data=f"mafia_start_{room_id}")],
        [InlineKeyboardButton(text="Обновить", callback_data=f"mafia_refresh_{room_id}")],
        [InlineKeyboardButton(text="Выйти", callback_data=f"mafia_leave_{room_id}")],
        [InlineKeyboardButton(text="Назад к комнатам", callback_data="mafia_rooms_list")]
    ])
    
    full_info = f"КОМНАТА СОЗДАНА!\n\n{room_info}\n\n{roles_explanation}\n\n{mafia_rules_text}"
    
    await callback.message.answer(
        full_info,
        reply_markup=room_keyboard
    )


@dp.callback_query(lambda c: c.data == "mafia_join_room")
async def process_mafia_join_room_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    await state.set_state(JoinMafiaRoom.waiting_for_room_id)
    await callback.message.answer(
        "ПРИСОЕДИНЕНИЕ К КОМНАТЕ\n\n"
        "Введите ID комнаты (число):"
    )


@dp.message(JoinMafiaRoom.waiting_for_room_id)
async def process_mafia_join_room_id(message: Message, state: FSMContext):
    try:
        room_id = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите числовой ID комнаты:")
        return
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await message.answer(f"Комната с ID {room_id} не найдена. Проверьте ID и попробуйте снова.")
        return
    
    room = mafia_rooms[room_id]
    
    if room.status != "waiting":
        await message.answer("В этой комнате уже идет игра. Выберите другую.")
        return
    
    user_id = message.from_user.id
    user_name = message.from_user.full_name or message.from_user.username or f"Игрок{user_id}"
    
    success, result = room.add_player(user_id, user_name)
    
    if success:
        await state.clear()
        await message.answer(f"✅ {result}")
        
        room_info = room.get_room_info()
        
        room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Обновить", callback_data=f"mafia_refresh_{room_id}")],
            [InlineKeyboardButton(text="Выйти", callback_data=f"mafia_leave_{room_id}")],
            [InlineKeyboardButton(text="Назад к комнатам", callback_data="mafia_rooms_list")]
        ])
        
        await message.answer(
            f"ВЫ В КОМНАТЕ:\n\n{room_info}",
            reply_markup=room_keyboard
        )
    else:
        await message.answer(f"❌ {result}")


@dp.callback_query(lambda c: c.data.startswith("mafia_join_"))
async def process_mafia_join_by_id(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("mafia_join_", ""))
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = mafia_rooms[room_id]
    
    if room.status != "waiting":
        await callback.message.answer("В этой комнате уже идет игра.")
        return
    
    user_id = callback.from_user.id
    user_name = callback.from_user.full_name or callback.from_user.username or f"Игрок{user_id}"
    
    success, result = room.add_player(user_id, user_name)
    
    if success:
        await callback.message.answer(f"✅ {result}")
        
        room_info = room.get_room_info()
        
        room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Обновить", callback_data=f"mafia_refresh_{room_id}")],
            [InlineKeyboardButton(text="Выйти", callback_data=f"mafia_leave_{room_id}")],
            [InlineKeyboardButton(text="Назад к комнатам", callback_data="mafia_rooms_list")]
        ])
        
        await callback.message.answer(
            f"ВЫ В КОМНАТЕ:\n\n{room_info}",
            reply_markup=room_keyboard
        )
    else:
        await callback.message.answer(f"❌ {result}")


@dp.callback_query(lambda c: c.data.startswith("mafia_refresh_"))
async def process_mafia_refresh(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("mafia_refresh_", ""))
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = mafia_rooms[room_id]
    room_info = room.get_room_info()
    
    room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Присоединиться", callback_data=f"mafia_join_{room_id}")],
        [InlineKeyboardButton(text="Обновить", callback_data=f"mafia_refresh_{room_id}")],
        [InlineKeyboardButton(text="Назад к комнатам", callback_data="mafia_rooms_list")]
    ])
    
    if callback.from_user.id == room.creator_id and room.status == "waiting":
        room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Присоединиться", callback_data=f"mafia_join_{room_id}")],
            [InlineKeyboardButton(text="Начать игру", callback_data=f"mafia_start_{room_id}")],
            [InlineKeyboardButton(text="Обновить", callback_data=f"mafia_refresh_{room_id}")],
            [InlineKeyboardButton(text="Назад к комнатам", callback_data="mafia_rooms_list")]
        ])
    
    await callback.message.edit_text(
        f"ИНФОРМАЦИЯ О КОМНАТЕ:\n\n{room_info}",
        reply_markup=room_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("mafia_leave_"))
async def process_mafia_leave(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("mafia_leave_", ""))
    user_id = callback.from_user.id
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = mafia_rooms[room_id]
    
    if room.status != "waiting":
        await callback.message.answer("Нельзя выйти из игры после начала.")
        return
    
    room.remove_player(user_id)
    
    await callback.message.answer("Вы вышли из комнаты.")
    
    if len(room.players) == 0:
        del mafia_rooms[room_id]
        await callback.message.answer("Комната удалена (все игроки вышли).")
    else:
        await process_mafia_rooms_list(callback)


# ==================== ИГРА 4: МАФИЯ - ИГРОВОЙ ПРОЦЕСС ====================

@dp.callback_query(lambda c: c.data.startswith("mafia_start_"))
async def process_mafia_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    room_id = int(callback.data.replace("mafia_start_", ""))
    user_id = callback.from_user.id
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = mafia_rooms[room_id]
    
    if user_id != room.creator_id:
        await callback.message.answer("Только создатель комнаты может начать игру!")
        return
    
    if not room.can_start():
        min_players = room.get_min_players()
        await callback.message.answer(
            f"Недостаточно игроков для начала!\n"
            f"Сейчас: {room.get_player_count()}, нужно минимум: {min_players}"
        )
        return
    
    game = room.start_game()
    
    for player in room.players:
        player_id = player["id"]
        player_name = player["name"]
        role = game.get_role_name(player_id)
        role_desc = game.get_role_description(player_id)
        
        try:
            await callback.bot.send_message(
                player_id,
                f"ИГРА МАФИЯ НАЧАЛАСЬ!\n\n"
                f"Комната: {room.room_name}\n"
                f"Ваша роль: {role}\n\n"
                f"{role_desc}\n\n"
                f"Игра будет проходить в общем чате. Следите за обновлениями!"
            )
        except:
            pass
    
    await show_mafia_night(callback.message, room, game)


async def show_mafia_night(message, room, game):
    game.phase = "night"
    game.day_count += 1
    
    status_text = game.get_game_status()
    
    mafia_keyboard = None
    if game.mafia:
        mafia_keyboard_buttons = []
        for target in game.players:
            target_id = target["id"]
            target_name = target["name"]
            if target_id in game.alive and target_id not in game.mafia:
                mafia_keyboard_buttons.append(
                    [InlineKeyboardButton(text=f"Убить {target_name}", callback_data=f"mafia_action_kill_{room.room_id}_{target_id}")]
                )
        mafia_keyboard_buttons.append([InlineKeyboardButton(text="Пропустить ночь", callback_data=f"mafia_action_skip_{room.room_id}")])
        mafia_keyboard = InlineKeyboardMarkup(inline_keyboard=mafia_keyboard_buttons)
    
    common_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Обновить статус", callback_data=f"mafia_status_{room.room_id}")]
    ])
    
    msg = await message.answer(
        f"НОЧЬ {game.day_count}\n\n{status_text}\n\n"
        f"Мафия выбирает жертву...",
        reply_markup=common_keyboard
    )
    game.night_message_id = msg.message_id
    
    for mafia_id in game.mafia:
        try:
            await message.bot.send_message(
                mafia_id,
                f"НОЧЬ {game.day_count}\n\n"
                f"Вы - МАФИЯ\n\n"
                f"Выберите игрока для убийства:",
                reply_markup=mafia_keyboard
            )
        except:
            pass
    
    if game.doctor:
        doctor_keyboard_buttons = []
        for target in game.players:
            target_id = target["id"]
            target_name = target["name"]
            if target_id in game.alive and target_id != game.doctor:
                doctor_keyboard_buttons.append(
                    [InlineKeyboardButton(text=f"Лечить {target_name}", callback_data=f"mafia_action_heal_{room.room_id}_{target_id}")]
                )
        doctor_keyboard_buttons.append([InlineKeyboardButton(text="Пропустить", callback_data=f"mafia_action_skip_{room.room_id}")])
        doctor_keyboard = InlineKeyboardMarkup(inline_keyboard=doctor_keyboard_buttons)
        
        try:
            await message.bot.send_message(
                game.doctor,
                f"НОЧЬ {game.day_count}\n\n"
                f"Вы - ДОКТОР\n\n"
                f"Выберите игрока для лечения:",
                reply_markup=doctor_keyboard
            )
        except:
            pass
    
    if game.prostitute:
        prostitute_keyboard_buttons = []
        for target in game.players:
            target_id = target["id"]
            target_name = target["name"]
            if target_id in game.alive and target_id != game.prostitute:
                prostitute_keyboard_buttons.append(
                    [InlineKeyboardButton(text=f"Посетить {target_name}", callback_data=f"mafia_action_visit_{room.room_id}_{target_id}")]
                )
        prostitute_keyboard_buttons.append([InlineKeyboardButton(text="Пропустить", callback_data=f"mafia_action_skip_{room.room_id}")])
        prostitute_keyboard = InlineKeyboardMarkup(inline_keyboard=prostitute_keyboard_buttons)
        
        try:
            await message.bot.send_message(
                game.prostitute,
                f"НОЧЬ {game.day_count}\n\n"
                f"Вы - ПРОСТИТУТКА\n\n"
                f"Выберите игрока для посещения:",
                reply_markup=prostitute_keyboard
            )
        except:
            pass


@dp.callback_query(lambda c: c.data.startswith("mafia_action_"))
async def process_mafia_action(callback: CallbackQuery):
    await callback.answer()
    
    parts = callback.data.split("_")
    action = parts[2]
    room_id = int(parts[3])
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = mafia_rooms[room_id]
    game = room.game
    
    if not game:
        await callback.message.answer("Игра не найдена.")
        return
    
    user_id = callback.from_user.id
    
    if action == "skip":
        await callback.message.edit_text("Действие пропущено. Ожидайте окончания ночи.")
        return
    
    target_id = int(parts[4])
    
    if action == "kill":
        if user_id not in game.mafia:
            await callback.message.answer("Только мафия может убивать!")
            return
        success, msg = game.night_action(user_id, target_id, "mafia")
        await callback.message.edit_text(msg)
    
    elif action == "heal":
        if user_id != game.doctor:
            await callback.message.answer("Только доктор может лечить!")
            return
        success, msg = game.night_action(user_id, target_id, "doctor")
        await callback.message.edit_text(msg)
    
    elif action == "visit":
        if user_id != game.prostitute:
            await callback.message.answer("Только проститутка может посещать!")
            return
        success, msg = game.night_action(user_id, target_id, "prostitute")
        await callback.message.edit_text(msg)
    
    all_actions = True
    if game.mafia and not game.night_actions["mafia"]:
        all_actions = False
    if game.doctor and not game.night_actions["doctor"]:
        all_actions = False
    if game.prostitute and not game.night_actions["prostitute"]:
        all_actions = False
    
    if all_actions:
        killed, night_result = game.resolve_night()
        
        winner, winner_message = game.check_winner()
        if winner:
            await callback.message.bot.send_message(
                callback.message.chat.id,
                f"НОЧЬ ЗАВЕРШЕНА\n\n{night_result}\n\n{winner_message}\n\n"
                f"ИТОГИ ИГРЫ:\n"
            )
            
            results = "ФИНАЛЬНЫЕ РОЛИ:\n"
            for player in room.players:
                player_name = player["name"]
                player_role = game.get_role_name(player["id"])
                status = "выжил" if player["id"] in game.alive else "мертв"
                results += f"• {player_name} - {player_role} ({status})\n"
            
            await callback.message.bot.send_message(
                callback.message.chat.id,
                results
            )
            
            del mafia_rooms[room_id]
            return
        
        await show_mafia_day(callback.message, room, game, night_result)


async def show_mafia_day(message, room, game, night_result):
    game.phase = "day"
    
    status_text = game.get_game_status()
    
    day_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Голосовать", callback_data=f"mafia_vote_start_{room.room_id}")],
        [InlineKeyboardButton(text="Обновить статус", callback_data=f"mafia_status_{room.room_id}")]
    ])
    
    await message.bot.send_message(
        message.chat.id,
        f"ДЕНЬ {game.day_count}\n\n{night_result}\n\n{status_text}\n\n"
        f"Начинается голосование!",
        reply_markup=day_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("mafia_vote_start_"))
async def process_mafia_vote_start(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("mafia_vote_start_", ""))
    user_id = callback.from_user.id
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = mafia_rooms[room_id]
    game = room.game
    
    if not game:
        await callback.message.answer("Игра не найдена.")
        return
    
    if not game.is_alive(user_id):
        await callback.message.answer("Мертвые не голосуют!")
        return
    
    vote_keyboard_buttons = []
    for player in game.players:
        player_id = player["id"]
        player_name = player["name"]
        if player_id in game.alive and player_id != user_id:
            vote_keyboard_buttons.append(
                [InlineKeyboardButton(text=player_name, callback_data=f"mafia_vote_for_{room.room_id}_{player_id}")]
            )
    
    vote_keyboard_buttons.append([InlineKeyboardButton(text="Отмена", callback_data=f"mafia_status_{room.room_id}")])
    vote_keyboard = InlineKeyboardMarkup(inline_keyboard=vote_keyboard_buttons)
    
    await callback.message.answer(
        "За кого голосуете?",
        reply_markup=vote_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("mafia_vote_for_"))
async def process_mafia_vote(callback: CallbackQuery):
    await callback.answer()
    
    parts = callback.data.split("_")
    room_id = int(parts[3])
    target_id = int(parts[4])
    user_id = callback.from_user.id
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = mafia_rooms[room_id]
    game = room.game
    
    if not game:
        await callback.message.answer("Игра не найдена.")
        return
    
    if game.vote(user_id, target_id):
        await callback.message.edit_text("Ваш голос учтен!")
        
        alive_count = len(game.alive)
        voted_count = len(game.votes)
        
        if voted_count >= alive_count - 1:
            eliminated, result = game.resolve_voting()
            
            if eliminated:
                await callback.message.bot.send_message(
                    callback.message.chat.id,
                    result
                )
                
                winner, winner_message = game.check_winner()
                if winner:
                    await callback.message.bot.send_message(
                        callback.message.chat.id,
                        f"{winner_message}\n\nИТОГИ ИГРЫ:"
                    )
                    
                    results = "ФИНАЛЬНЫЕ РОЛИ:\n"
                    for player in room.players:
                        player_name = player["name"]
                        player_role = game.get_role_name(player["id"])
                        status = "выжил" if player["id"] in game.alive else "мертв"
                        results += f"• {player_name} - {player_role} ({status})\n"
                    
                    await callback.message.bot.send_message(
                        callback.message.chat.id,
                        results
                    )
                    
                    del mafia_rooms[room_id]
                    return
                
                await show_mafia_night(callback.message, room, game)
            elif result:
                await callback.message.bot.send_message(
                    callback.message.chat.id,
                    result + " Голосуйте снова!"
                )
    else:
        await callback.message.answer("Нельзя голосовать за себя или мертвого!")


@dp.callback_query(lambda c: c.data.startswith("mafia_status_"))
async def process_mafia_status(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("mafia_status_", ""))
    
    global mafia_rooms
    
    if room_id not in mafia_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = mafia_rooms[room_id]
    game = room.game
    
    if not game:
        await callback.message.answer("Игра не найдена.")
        return
    
    status_text = game.get_game_status()
    phase_text = "НОЧЬ" if game.phase == "night" else "ДЕНЬ"
    
    await callback.message.answer(f"{phase_text} {game.day_count}\n\n{status_text}")


# ==================== ИГРА 5: БУНКЕР - КОМНАТЫ ====================

@dp.callback_query(lambda c: c.data == "bunker_rooms_list")
async def process_bunker_rooms_list(callback: CallbackQuery):
    await callback.answer()
    
    global bunker_rooms
    
    if not bunker_rooms:
        rooms_text = "НЕТ АКТИВНЫХ КОМНАТ\n\nСоздайте новую комнату!"
    else:
        rooms_text = "ДОСТУПНЫЕ КОМНАТЫ:\n\n"
        for room_id, room in bunker_rooms.items():
            if room.status == "waiting":
                rooms_text += f"ID: {room_id} | {room.room_name}\n"
                rooms_text += f"Создатель: {room.creator_name}\n"
                rooms_text += f"Игроков: {room.get_player_count()}/{room.max_players}\n"
                rooms_text += f"Мест в бункере: {room.bunker_capacity}\n"
                rooms_text += "-" * 20 + "\n"
    
    rooms_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Создать новую комнату", callback_data="bunker_create_room")],
        [InlineKeyboardButton(text="Присоединиться к комнате", callback_data="bunker_join_room")],
        [InlineKeyboardButton(text="Правила игры", callback_data="bunker_rules")],
        [InlineKeyboardButton(text="Назад в меню игр", callback_data="games_menu")]
    ])
    
    await callback.message.answer(
        rooms_text,
        reply_markup=rooms_keyboard
    )


@dp.callback_query(lambda c: c.data == "bunker_rules")
async def process_bunker_rules(callback: CallbackQuery):
    await callback.answer()
    
    back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад к комнатам", callback_data="bunker_rooms_list")]
    ])
    
    await callback.message.answer(
        bunker_rules_text,
        reply_markup=back_keyboard
    )


@dp.callback_query(lambda c: c.data == "bunker_create_room")
async def process_bunker_create_room_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    await state.set_state(CreateBunkerRoom.waiting_for_room_name)
    await callback.message.answer(
        "СОЗДАНИЕ КОМНАТЫ ДЛЯ БУНКЕРА\n\n"
        "Введите название комнаты:"
    )


@dp.message(CreateBunkerRoom.waiting_for_room_name)
async def process_bunker_create_room_name(message: Message, state: FSMContext):
    room_name = message.text.strip()
    
    if len(room_name) < 3 or len(room_name) > 30:
        await message.answer("Название должно быть от 3 до 30 символов. Попробуйте снова:")
        return
    
    await state.update_data(room_name=room_name)
    await state.set_state(CreateBunkerRoom.waiting_for_players_count)
    
    await message.answer(
        "Введите максимальное количество игроков (от 3 до 10):"
    )


@dp.message(CreateBunkerRoom.waiting_for_players_count)
async def process_bunker_create_players_count(message: Message, state: FSMContext):
    try:
        max_players = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число от 3 до 10:")
        return
    
    if max_players < 3 or max_players > 10:
        await message.answer("Количество игроков должно быть от 3 до 10. Попробуйте снова:")
        return
    
    await state.update_data(max_players=max_players)
    await state.set_state(CreateBunkerRoom.waiting_for_bunker_capacity)
    
    await message.answer(
        f"Введите количество мест в бункере (должно быть меньше {max_players}):"
    )


@dp.message(CreateBunkerRoom.waiting_for_bunker_capacity)
async def process_bunker_create_capacity(message: Message, state: FSMContext):
    try:
        bunker_capacity = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return
    
    data = await state.get_data()
    max_players = data.get("max_players")
    
    if bunker_capacity >= max_players or bunker_capacity < 1:
        await message.answer(f"Мест в бункере должно быть меньше {max_players} и больше 0. Попробуйте снова:")
        return
    
    room_name = data.get("room_name")
    
    user_id = message.from_user.id
    user_name = message.from_user.full_name or message.from_user.username or f"Игрок{user_id}"
    
    global bunker_rooms, bunker_room_counter
    
    room_id = bunker_room_counter
    bunker_room_counter += 1
    
    new_room = BunkerRoom(room_id, room_name, user_id, user_name, max_players, bunker_capacity)
    bunker_rooms[room_id] = new_room
    
    await state.clear()
    
    room_info = new_room.get_room_info()
    
    room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Присоединиться к комнате", callback_data=f"bunker_join_{room_id}")],
        [InlineKeyboardButton(text="Начать игру", callback_data=f"bunker_start_{room_id}")],
        [InlineKeyboardButton(text="Обновить", callback_data=f"bunker_refresh_{room_id}")],
        [InlineKeyboardButton(text="Выйти", callback_data=f"bunker_leave_{room_id}")],
        [InlineKeyboardButton(text="Назад к комнатам", callback_data="bunker_rooms_list")]
    ])
    
    full_info = f"КОМНАТА СОЗДАНА!\n\n{room_info}\n\n{bunker_rules_text}"
    
    await message.answer(
        full_info,
        reply_markup=room_keyboard
    )


@dp.callback_query(lambda c: c.data == "bunker_join_room")
async def process_bunker_join_room_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    await state.set_state(JoinBunkerRoom.waiting_for_room_id)
    await callback.message.answer(
        "ПРИСОЕДИНЕНИЕ К КОМНАТЕ\n\n"
        "Введите ID комнаты (число):"
    )


@dp.message(JoinBunkerRoom.waiting_for_room_id)
async def process_bunker_join_room_id(message: Message, state: FSMContext):
    try:
        room_id = int(message.text.strip())
    except ValueError:
        await message.answer("Пожалуйста, введите числовой ID комнаты:")
        return
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await message.answer(f"Комната с ID {room_id} не найдена. Проверьте ID и попробуйте снова.")
        return
    
    room = bunker_rooms[room_id]
    
    if room.status != "waiting":
        await message.answer("В этой комнате уже идет игра. Выберите другую.")
        return
    
    user_id = message.from_user.id
    user_name = message.from_user.full_name or message.from_user.username or f"Игрок{user_id}"
    
    success, result = room.add_player(user_id, user_name)
    
    if success:
        await state.clear()
        await message.answer(f"✅ {result}")
        
        room_info = room.get_room_info()
        
        room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Обновить", callback_data=f"bunker_refresh_{room_id}")],
            [InlineKeyboardButton(text="Выйти", callback_data=f"bunker_leave_{room_id}")],
            [InlineKeyboardButton(text="Назад к комнатам", callback_data="bunker_rooms_list")]
        ])
        
        await message.answer(
            f"ВЫ В КОМНАТЕ:\n\n{room_info}",
            reply_markup=room_keyboard
        )
    else:
        await message.answer(f"❌ {result}")


@dp.callback_query(lambda c: c.data.startswith("bunker_join_"))
async def process_bunker_join_by_id(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_join_", ""))
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    if room.status != "waiting":
        await callback.message.answer("В этой комнате уже идет игра.")
        return
    
    user_id = callback.from_user.id
    user_name = callback.from_user.full_name or callback.from_user.username or f"Игрок{user_id}"
    
    success, result = room.add_player(user_id, user_name)
    
    if success:
        await callback.message.answer(f"✅ {result}")
        
        room_info = room.get_room_info()
        
        room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Обновить", callback_data=f"bunker_refresh_{room_id}")],
            [InlineKeyboardButton(text="Выйти", callback_data=f"bunker_leave_{room_id}")],
            [InlineKeyboardButton(text="Назад к комнатам", callback_data="bunker_rooms_list")]
        ])
        
        await callback.message.answer(
            f"ВЫ В КОМНАТЕ:\n\n{room_info}",
            reply_markup=room_keyboard
        )
    else:
        await callback.message.answer(f"❌ {result}")


@dp.callback_query(lambda c: c.data.startswith("bunker_refresh_"))
async def process_bunker_refresh(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_refresh_", ""))
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = bunker_rooms[room_id]
    room_info = room.get_room_info()
    
    room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Присоединиться", callback_data=f"bunker_join_{room_id}")],
        [InlineKeyboardButton(text="Обновить", callback_data=f"bunker_refresh_{room_id}")],
        [InlineKeyboardButton(text="Назад к комнатам", callback_data="bunker_rooms_list")]
    ])
    
    if callback.from_user.id == room.creator_id and room.status == "waiting":
        room_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Присоединиться", callback_data=f"bunker_join_{room_id}")],
            [InlineKeyboardButton(text="Начать игру", callback_data=f"bunker_start_{room_id}")],
            [InlineKeyboardButton(text="Обновить", callback_data=f"bunker_refresh_{room_id}")],
            [InlineKeyboardButton(text="Назад к комнатам", callback_data="bunker_rooms_list")]
        ])
    
    await callback.message.edit_text(
        f"ИНФОРМАЦИЯ О КОМНАТЕ:\n\n{room_info}",
        reply_markup=room_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("bunker_leave_"))
async def process_bunker_leave(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_leave_", ""))
    user_id = callback.from_user.id
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    if room.status != "waiting":
        await callback.message.answer("Нельзя выйти из игры после начала.")
        return
    
    room.remove_player(user_id)
    
    await callback.message.answer("Вы вышли из комнаты.")
    
    if len(room.players) == 0:
        del bunker_rooms[room_id]
        await callback.message.answer("Комната удалена (все игроки вышли).")
    else:
        await process_bunker_rooms_list(callback)


# ==================== ИГРА 5: БУНКЕР - ИГРОВОЙ ПРОЦЕСС ====================

@dp.callback_query(lambda c: c.data.startswith("bunker_start_"))
async def process_bunker_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_start_", ""))
    user_id = callback.from_user.id
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer(f"Комната с ID {room_id} не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    if user_id != room.creator_id:
        await callback.message.answer("Только создатель комнаты может начать игру!")
        return
    
    if not room.can_start():
        await callback.message.answer(
            f"Недостаточно игроков для начала!\n"
            f"Нужно минимум 3 игрока и игроков должно быть больше, чем мест в бункере.\n"
            f"Сейчас игроков: {room.get_player_count()}, мест в бункере: {room.bunker_capacity}"
        )
        return
    
    room.start_game()
    
    for player in room.players:
        player_id = player["id"]
        player_name = player["name"]
        card_text = room.get_card_text(player_id)
        
        try:
            await callback.bot.send_message(
                player_id,
                f"ИГРА БУНКЕР НАЧАЛАСЬ!\n\n"
                f"Комната: {room.room_name}\n"
                f"Мест в бункере: {room.bunker_capacity}\n"
                f"Всего игроков: {len(room.players)}\n\n"
                f"{card_text}\n\n"
                f"Игра будет проходить в общем чате. Следите за обновлениями!"
            )
        except:
            pass
    
    await show_bunker_discussion(callback.message, room)


async def show_bunker_discussion(message, room):
    status_text = room.get_game_status()
    
    discussion_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Моя карточка", callback_data=f"bunker_my_card_{room.room_id}")],
        [InlineKeyboardButton(text="Голосовать", callback_data=f"bunker_vote_start_{room.room_id}")],
        [InlineKeyboardButton(text="Обновить статус", callback_data=f"bunker_status_{room.room_id}")]
    ])
    
    await message.bot.send_message(
        message.chat.id,
        f"ОБСУЖДЕНИЕ\n\n{status_text}\n\n"
        f"Игроки обсуждают, кто достоин попасть в бункер.\n"
        f"Когда будете готовы - начинайте голосование!",
        reply_markup=discussion_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("bunker_my_card_"))
async def process_bunker_my_card(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_my_card_", ""))
    user_id = callback.from_user.id
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    card_text = room.get_card_text(user_id)
    
    await callback.message.answer(card_text)


@dp.callback_query(lambda c: c.data.startswith("bunker_vote_start_"))
async def process_bunker_vote_start(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_vote_start_", ""))
    user_id = callback.from_user.id
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    if user_id not in room.alive:
        await callback.message.answer("Вы уже исключены и не можете голосовать!")
        return
    
    vote_keyboard_buttons = []
    for player in room.players:
        player_id = player["id"]
        player_name = player["name"]
        if player_id in room.alive and player_id != user_id:
            vote_keyboard_buttons.append(
                [InlineKeyboardButton(text=player_name, callback_data=f"bunker_vote_for_{room.room_id}_{player_id}")]
            )
    
    vote_keyboard_buttons.append([InlineKeyboardButton(text="Отмена", callback_data=f"bunker_status_{room.room_id}")])
    vote_keyboard = InlineKeyboardMarkup(inline_keyboard=vote_keyboard_buttons)
    
    await callback.message.answer(
        "За кого голосуете?",
        reply_markup=vote_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("bunker_vote_for_"))
async def process_bunker_vote(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    parts = callback.data.split("_")
    room_id = int(parts[3])
    target_id = int(parts[4])
    user_id = callback.from_user.id
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    if user_id not in room.alive:
        await callback.message.answer("Вы уже исключены и не можете голосовать!")
        return
    
    await state.update_data(bunker_vote_target=target_id, bunker_room_id=room_id)
    await state.set_state(BunkerGamePlay.voting_phase)
    
    confirm_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Подтвердить", callback_data=f"bunker_vote_confirm")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data=f"bunker_status_{room_id}")]
    ])
    
    target_name = "Неизвестно"
    for player in room.players:
        if player["id"] == target_id:
            target_name = player["name"]
            break
    
    await callback.message.answer(
        f"Вы хотите исключить игрока {target_name}?\n\n"
        f"После подтверждения голос будет учтен.",
        reply_markup=confirm_keyboard
    )


@dp.callback_query(lambda c: c.data == "bunker_vote_confirm")
async def process_bunker_vote_confirm(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    data = await state.get_data()
    room_id = data.get("bunker_room_id")
    target_id = data.get("bunker_vote_target")
    user_id = callback.from_user.id
    
    await state.clear()
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = bunker_rooms[room_id]
    
    room.exclude_player(target_id)
    
    target_name = "Неизвестно"
    for player in room.players:
        if player["id"] == target_id:
            target_name = player["name"]
            break
    
    await callback.message.edit_text(f"Игрок {target_name} исключен из игры!")
    
    if room.is_game_over():
        winners_text = "ПОБЕДИТЕЛИ (попадают в бункер):\n"
        for player in room.players:
            if player["id"] in room.alive:
                card = room.player_cards.get(player["id"], {})
                card_info = f"{player['name']} - {card.get('profession', '')}, {card.get('age', '')} лет"
                winners_text += f"• {card_info}\n"
        
        await callback.message.bot.send_message(
            callback.message.chat.id,
            f"ИГРА ОКОНЧЕНА!\n\n{winners_text}"
        )
        
        del bunker_rooms[room_id]
    else:
        status_text = room.get_game_status()
        
        discussion_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Моя карточка", callback_data=f"bunker_my_card_{room.room_id}")],
            [InlineKeyboardButton(text="Голосовать", callback_data=f"bunker_vote_start_{room.room_id}")],
            [InlineKeyboardButton(text="Обновить статус", callback_data=f"bunker_status_{room.room_id}")]
        ])
        
        await callback.message.bot.send_message(
            callback.message.chat.id,
            f"ОБСУЖДЕНИЕ ПРОДОЛЖАЕТСЯ\n\n{status_text}",
            reply_markup=discussion_keyboard
        )


@dp.callback_query(lambda c: c.data.startswith("bunker_status_"))
async def process_bunker_status(callback: CallbackQuery):
    await callback.answer()
    
    room_id = int(callback.data.replace("bunker_status_", ""))
    
    global bunker_rooms
    
    if room_id not in bunker_rooms:
        await callback.message.answer("Комната не найдена.")
        return
    
    room = bunker_rooms[room_id]
    status_text = room.get_game_status()
    
    await callback.message.answer(status_text)


# ==================== ГДЗ С ОНЛАЙН КНОПКАМИ ====================


gdz_links = {
    "russian": {
        "name": "Русский язык",
        "part1": "https://budu5.com/gdz/view/73?ysclid=mlldtp9e3e67391755#chapter-gdz-180",
        "part2": "https://budu5.com/gdz/view/73?ysclid=mlldtp9e3e67391755#chapter-gdz-180"
    },
    "history": {
        "name": "История",
        "part1": "https://rutube.ru/video/f3b615db135287a64584737e664e1e4b/?r=plwd",
        "part2": "https://gdz.ru/class-7/istoriya/medinskij-torkunov/",
        "part3": "https://gdzbakulin.ru/7-klass/istoriya/konturni"
    },
    "algebra": {
        "name": "Алгебра",
        "part1": "https://budu5.com/gdz/view/296?ysclid=mlldzlmdaj836070987"
    },
    "geometry": {
        "name": "Геометрия",
        "part1": "https://budu5.com/gdz/view/63?ysclid=mlle2do4q9381978707"
    },
    "physics": {
        "name": "Физика",
        "part1": "https://gdz.ru/class-7/fizika/peryshkin-7/"
    },
    "geography": {
        "name": "География",
        "part1": "https://gdz.ru/class-7/geografiya/alekseev/",
        "part2": "https://reshalka.com/uchebniki/7-klass/geography/nicolina1?ysclid=mllednxtha686110415"
    },
    "english": {
        "name": "Английский язык",
        "part1": "https://гдз.рф/po-anglijskomu-yazyku/7-klass/afanaseva-miheeva?ysclid=mllefxhbav293933484"
    },
    "literature": {
        "name": "Литература",
        "part1": "https://budu5.com/gdz/view/227?ysclid=mllellh7z5230328672",
        "part2": "https://budu5.com/gdz/view/227?ysclid=mllellh7z5230328672"
    }
}


@dp.callback_query(lambda c: c.data.startswith("gdz_"))
async def process_gdz_selection(callback: CallbackQuery):
    await callback.answer()
    
    subject_key = callback.data.replace("gdz_", "")
    
    if subject_key in gdz_links:
        subject = gdz_links[subject_key]
        
        log_user_action(callback.from_user.id, f"Просмотрел ГДЗ по {subject['name']}")
        
        keyboard_buttons = []
        
        if subject_key == "history":
            keyboard_buttons.append([InlineKeyboardButton(text="Всеобщая история", url=subject["part1"])])
            keyboard_buttons.append([InlineKeyboardButton(text="История России", url=subject["part2"])])
            keyboard_buttons.append([InlineKeyboardButton(text="Контурные карты", url=subject["part3"])])
        
        elif subject_key == "geography":
            keyboard_buttons.append([InlineKeyboardButton(text="Учебник", url=subject["part1"])])
            keyboard_buttons.append([InlineKeyboardButton(text="Рабочая тетрадь", url=subject["part2"])])
        
        elif subject_key == "algebra" or subject_key == "geometry" or subject_key == "physics" or subject_key == "english":
            keyboard_buttons.append([InlineKeyboardButton(text="1 часть", url=subject["part1"])])
        
        elif subject_key == "russian" or subject_key == "literature":
            keyboard_buttons.append([InlineKeyboardButton(text="1 часть", url=subject["part1"])])
            keyboard_buttons.append([InlineKeyboardButton(text="2 часть", url=subject["part2"])])
        
        keyboard_buttons.append([InlineKeyboardButton(text="Назад в панель ученика", callback_data="back_to_student_panel")])
        
        gdz_keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
        
        await callback.message.answer(
            f"ГДЗ по предмету: {subject['name']}\n\n"
            f"Выберите нужный материал:",
            reply_markup=gdz_keyboard
        )
    else:
        await callback.message.answer("Предмет не найден")


@dp.callback_query(lambda c: c.data == "back_to_student_panel")
async def process_back_to_student_panel(callback: CallbackQuery):
    await callback.answer()
    user_info = get_user_info(callback.from_user.id)
    await show_student_panel(callback.message, user_info)


# ==================== СООБЩЕНИЕ ВСЕМ УЧАСТНИКАМ (от ученика) ====================


@dp.callback_query(lambda c: c.data == "student_announcement")
async def process_student_announcement_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    if callback.from_user.id not in STUDENT_IDS:
        await callback.message.answer("У вас нет прав для отправки сообщений всем участникам!")
        return
    
    await state.set_state(StudentAnnouncement.waiting_for_announcement)
    await callback.message.answer(
        "Отправка сообщения ВСЕМ пользователям бота\n\n"
        "Введите текст объявления, которое нужно отправить всем:\n"
        "(или отправьте /cancel для отмены)"
    )


@dp.message(StudentAnnouncement.waiting_for_announcement)
async def process_student_announcement_send(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Отправка объявления отменена.")
        user_info = get_user_info(message.from_user.id)
        await show_student_panel(message, user_info)
        return
    
    announcement_text = message.text
    user_info = get_user_info(message.from_user.id)
    sender_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip() or "Ученик"
    
    all_users = get_all_users()
    
    if len(all_users) == 0:
        await message.answer("Нет пользователей для рассылки!")
        await state.clear()
        user_info = get_user_info(message.from_user.id)
        await show_student_panel(message, user_info)
        return
    
    status_msg = await message.answer(
        f"Начинаю рассылку...\n"
        f"Всего получателей: {len(all_users)}"
    )
    
    log_user_action(message.from_user.id, f"Отправил объявление всем пользователям")
    
    success_count, fail_count, failed_users = await send_broadcast(
        bot=message.bot,
        user_ids=all_users,
        text=announcement_text,
        sender_name=sender_name,
        sender_role="student",
        exclude_self=message.from_user.id
    )
    
    await status_msg.delete()
    
    report = (
        f"Рассылка завершена!\n\n"
        f"Статистика:\n"
        f"• Успешно отправлено: {success_count}\n"
        f"• Не доставлено: {fail_count}\n"
        f"• Всего пользователей: {len(all_users)}\n"
        f"• Пропущено (вы): 1\n\n"
        f"Текст объявления:\n{announcement_text}"
    )
    
    if fail_count > 0:
        report += f"\n\nОшибки отправки:\n"
        for uid in failed_users[:5]:
            user_info_failed = get_user_info(uid)
            if user_info_failed:
                name = f"{user_info_failed.get('first_name', '')} {user_info_failed.get('last_name', '')}".strip()
                report += f"• {name} (ID: {uid})\n"
            else:
                report += f"• ID: {uid}\n"
        if len(failed_users) > 5:
            report += f"• ... и еще {len(failed_users) - 5}"
    
    await message.answer(report)
    
    await state.clear()
    user_info = get_user_info(message.from_user.id)
    await show_student_panel(message, user_info)


# ==================== ВЫХОД ИЗ ПАНЕЛИ УЧЕНИКА ====================


@dp.callback_query(lambda c: c.data == "student_logout")
async def process_student_logout(callback: CallbackQuery):
    await callback.answer()
    
    log_user_action(callback.from_user.id, "Вышел из панели ученика")
    
    await callback.message.answer("Вы вышли из панели ученика.")
    user_info = get_user_info(callback.from_user.id)
    await show_main_menu(callback.message, user_info)


# ==================== РАСПИСАНИЕ УРОКОВ ====================

schedule_data = {
    "monday": {
        "name": "Понедельник",
        "lessons": [
            "-: Разговор о важном, 08:30—09:15",
            "2: Технология, 09:25—10:10",
            "3: Технология, 10:30—11:15",
            "4: Информатика, 11:25—12:10",
            "5: География, 12:20—13:05",
            "6: История, 13:15—14:00",
            "7: Англ. яз., 14:10—14:55"
        ]
    },
    "tuesday": {
        "name": "Вторник",
        "lessons": [
            "1: Вероятность и статистика, 08:30—09:15",
            "2: Музыка, 09:25—10:10",
            "3: Англ. яз., 10:30—11:15",
            "4: Геометрия, 11:25—12:10",
            "5: Русский язык, 12:20—13:05",
            "6: История, 13:15—14:00",
            "7: Биология, 14:10—14:55",
            "-: Марафон спортивных игр, 15:00—15:45"
        ]
    },
    "wednesday": {
        "name": "Среда",
        "lessons": [
            "1: История, 08:30—09:15",
            "2: Русский язык, 09:25—10:10",
            "3: Литература, 10:30—11:15",
            "4: Англ. яз., 11:25—12:10",
            "5: Алгебра, 12:20—13:05",
            "6: Геометрия, 13:15—14:00",
            "-: Функциональная грамотность, 15:00—15:45"
        ]
    },
    "thursday": {
        "name": "Четверг",
        "lessons": [
            "1: Физика, 08:30—09:15",
            "2: ИЗО, 09:25—10:10",
            "3: Алгебра, 10:30—11:15",
            "4: Англ. яз., 11:25—12:10",
            "5: География, 12:20—13:05",
            "6: Русский язык, 13:15—14:00",
            "7-: Билет в будущее, 14:10—14:55"
        ]
    },
    "friday": {
        "name": "Пятница",
        "lessons": [
            "1: Русский язык, 08:30—09:15",
            "2: Литература, 09:25—10:10",
            "3: Алгебра, 10:30—11:15",
            "4: Физика, 11:25—12:10",
            "5: Физкультура, 12:20—13:05",
            "6: Физкультура, 13:15—14:00",
            "7: Англ. яз., 14:10—14:55",
            "8: ОПВ, 14:55—15:40"
        ]
    }
}


@dp.callback_query(lambda c: c.data == "schedule")
async def process_schedule(callback: CallbackQuery):
    await callback.answer()
    
    schedule_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Понедельник", callback_data="day_monday")],
        [InlineKeyboardButton(text="Вторник", callback_data="day_tuesday")],
        [InlineKeyboardButton(text="Среда", callback_data="day_wednesday")],
        [InlineKeyboardButton(text="Четверг", callback_data="day_thursday")],
        [InlineKeyboardButton(text="Пятница", callback_data="day_friday")],
        [InlineKeyboardButton(text="Назад в меню", callback_data="back_to_main")]
    ])
    
    await callback.message.answer(
        "Выберите день недели:",
        reply_markup=schedule_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("day_"))
async def process_day_schedule(callback: CallbackQuery):
    await callback.answer()
    
    day_key = callback.data.replace("day_", "")
    
    if day_key in schedule_data:
        day = schedule_data[day_key]
        day_name = day["name"]
        
        schedule_text = f"{day_name.upper()}\n\n"
        for lesson in day["lessons"]:
            schedule_text += f"{lesson}\n"
        
        back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="Назад к дням", callback_data="schedule")],
            [InlineKeyboardButton(text="Назад в меню", callback_data="back_to_main")]
        ])
        
        await callback.message.answer(schedule_text, reply_markup=back_keyboard)
    else:
        await callback.message.answer("День не найден")


# ==================== ВАЖНАЯ ИНФОРМАЦИЯ ====================

@dp.callback_query(lambda c: c.data == "important_info")
async def process_important_info(callback: CallbackQuery):
    await callback.answer()
    
    messages = get_all_important_messages()
    
    if not messages:
        info_text = "ВАЖНАЯ ИНФОРМАЦИЯ\n\nПока нет важных сообщений."
    else:
        info_text = "ВАЖНАЯ ИНФОРМАЦИЯ\n\n"
        for msg in messages[-10:]:
            info_text += f"{msg['message']}\n"
            info_text += f"   От: {msg['user_name']} | {msg['date']}\n"
            if "last_edited" in msg:
                info_text += f"   (ред. {msg['last_edited']} от {msg['last_editor']})\n"
            info_text += "\n"
    
    back_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад в меню", callback_data="back_to_main")]
    ])
    
    await callback.message.answer(info_text, reply_markup=back_keyboard)


# ==================== ДОБАВЛЕНИЕ ВАЖНОЙ ИНФОРМАЦИИ (для учителей) ====================

@dp.callback_query(lambda c: c.data == "teacher_add_info")
async def process_teacher_add_info_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    if callback.from_user.id not in TEACHER_IDS and callback.from_user.id not in ADMIN_IDS:
        await callback.message.answer("У вас нет прав для добавления важной информации!")
        return
    
    await state.set_state(AddImportantInfo.waiting_for_info_text)
    await callback.message.answer(
        "Введите текст важной информации, которую хотите добавить:\n"
        "(или отправьте /cancel для отмены)"
    )


@dp.message(AddImportantInfo.waiting_for_info_text)
async def process_teacher_add_info_send(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Добавление отменено.")
        user_info = get_user_info(message.from_user.id)
        if message.from_user.id in TEACHER_IDS:
            await show_teacher_panel(message, user_info)
        else:
            await show_admin_panel(message, user_info)
        return
    
    info_text = message.text
    user_info = get_user_info(message.from_user.id)
    user_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip() or "Пользователь"
    
    add_important_message(message.from_user.id, user_name, info_text)
    
    log_user_action(message.from_user.id, f"Добавил важную информацию")
    
    await message.answer("Важная информация успешно добавлена!")
    
    await state.clear()
    if message.from_user.id in TEACHER_IDS:
        await show_teacher_panel(message, user_info)
    else:
        await show_admin_panel(message, user_info)


# ==================== ДОБАВЛЕНИЕ ВАЖНОЙ ИНФОРМАЦИИ (для админов из панели) ====================

@dp.callback_query(lambda c: c.data == "admin_add_info")
async def process_admin_add_info_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(AddImportantInfo.waiting_for_info_text)
    await callback.message.answer(
        "Введите текст важной информации, которую хотите добавить:\n"
        "(или отправьте /cancel для отмены)"
    )


# ==================== РЕДАКТИРОВАНИЕ ВАЖНОЙ ИНФОРМАЦИИ (для админов) ====================

@dp.callback_query(lambda c: c.data == "admin_edit_info")
async def process_admin_edit_info_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    messages = get_all_important_messages()
    
    if not messages:
        await callback.message.answer("Нет важных сообщений для редактирования.")
        user_info = get_user_info(callback.from_user.id)
        await show_admin_panel(callback.message, user_info)
        return
    
    keyboard_buttons = []
    for msg in messages[-10:]:
        short_text = msg['message'][:30] + "..." if len(msg['message']) > 30 else msg['message']
        keyboard_buttons.append(
            [InlineKeyboardButton(text=f"ID {msg['id']}: {short_text}", callback_data=f"edit_choose_{msg['id']}")]
        )
    
    keyboard_buttons.append([InlineKeyboardButton(text="Отмена", callback_data="admin_panel")])
    
    edit_keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    
    await callback.message.answer(
        "Выберите сообщение для редактирования:",
        reply_markup=edit_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("edit_choose_"))
async def process_edit_choose(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    message_id = int(callback.data.replace("edit_choose_", ""))
    msg = get_important_message_by_id(message_id)
    
    if not msg:
        await callback.message.answer("Сообщение не найдено.")
        user_info = get_user_info(callback.from_user.id)
        await show_admin_panel(callback.message, user_info)
        return
    
    await state.update_data(edit_message_id=message_id)
    await state.set_state(EditImportantInfo.waiting_for_new_text)
    
    await callback.message.answer(
        f"Текущий текст:\n{msg['message']}\n\n"
        f"Введите новый текст для этого сообщения:\n"
        f"(или отправьте /cancel для отмены)"
    )


@dp.message(EditImportantInfo.waiting_for_new_text)
async def process_edit_info_send(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Редактирование отменено.")
        user_info = get_user_info(message.from_user.id)
        await show_admin_panel(message, user_info)
        return
    
    new_text = message.text
    data = await state.get_data()
    message_id = data.get("edit_message_id")
    
    user_info = get_user_info(message.from_user.id)
    editor_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip() or "Администратор"
    
    update_important_message(message_id, new_text, message.from_user.id, editor_name)
    
    log_user_action(message.from_user.id, f"Отредактировал важную информацию ID {message_id}")
    
    await message.answer(f"Сообщение ID {message_id} успешно отредактировано!")
    
    await state.clear()
    await show_admin_panel(message, user_info)


# ==================== УДАЛЕНИЕ ВАЖНОЙ ИНФОРМАЦИИ (для админов) ====================

@dp.callback_query(lambda c: c.data == "admin_delete_info")
async def process_admin_delete_info(callback: CallbackQuery):
    await callback.answer()
    
    messages = get_all_important_messages()
    
    if not messages:
        await callback.message.answer("Нет важных сообщений для удаления.")
        user_info = get_user_info(callback.from_user.id)
        await show_admin_panel(callback.message, user_info)
        return
    
    keyboard_buttons = []
    for msg in messages[-10:]:
        short_text = msg['message'][:30] + "..." if len(msg['message']) > 30 else msg['message']
        keyboard_buttons.append(
            [InlineKeyboardButton(text=f"ID {msg['id']}: {short_text}", callback_data=f"delete_info_{msg['id']}")]
        )
    
    keyboard_buttons.append([InlineKeyboardButton(text="Отмена", callback_data="admin_panel")])
    
    delete_keyboard = InlineKeyboardMarkup(inline_keyboard=keyboard_buttons)
    
    await callback.message.answer(
        "Выберите сообщение для удаления:",
        reply_markup=delete_keyboard
    )


@dp.callback_query(lambda c: c.data.startswith("delete_info_"))
async def process_delete_info(callback: CallbackQuery):
    await callback.answer()
    
    message_id = int(callback.data.replace("delete_info_", ""))
    delete_important_message(message_id)
    
    log_user_action(callback.from_user.id, f"Удалил важную информацию ID {message_id}")
    
    await callback.message.answer(f"Сообщение ID {message_id} удалено.")
    
    user_info = get_user_info(callback.from_user.id)
    await show_admin_panel(callback.message, user_info)


# ==================== ФУНКЦИЯ ДЛЯ ПОЛУЧЕНИЯ РУССКОЙ ДАТЫ ====================

def get_russian_date():
    """Возвращает текущую дату на русском языке"""
    now = datetime.now()
    
    weekdays_russian = {
        0: "понедельник",
        1: "вторник", 
        2: "среда",
        3: "четверг",
        4: "пятница",
        5: "суббота",
        6: "воскресенье"
    }
    
    months_russian = {
        1: "января",
        2: "февраля",
        3: "марта",
        4: "апреля",
        5: "мая",
        6: "июня",
        7: "июля",
        8: "августа",
        9: "сентября",
        10: "октября",
        11: "ноября",
        12: "декабря"
    }
    
    weekday_russian = weekdays_russian[now.weekday()]
    month_russian = months_russian[now.month]
    
    date_info = {
        "full": f"{now.day} {month_russian} {now.year} года",
        "weekday": weekday_russian,
        "time": now.strftime("%H:%M:%S"),
        "short": now.strftime("%d.%m.%Y")
    }
    
    return date_info


# ==================== ПАНЕЛЬ УЧИТЕЛЯ ====================


@dp.callback_query(lambda c: c.data == "5")
async def process_teacher_button(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    user_id = callback.from_user.id
    user_info = get_user_info(user_id)
    
    if not user_info:
        await callback.message.answer("Сначала нужно зарегистрироваться! Нажмите /start")
        return
    
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    if user_id in TEACHER_IDS:
        await callback.message.answer(f"{user_info.get('first_name')}, вы уже в панели учителя!")
        log_user_action(user_id, "Вошел в панель учителя")
        await show_teacher_panel(callback.message, user_info)
    else:
        await state.set_state(TeacherAuth.waiting_password)
        await callback.message.answer("Введите пароль для доступа к панели учителя:")


@dp.message(TeacherAuth.waiting_password)
async def process_teacher_password(message: Message, state: FSMContext):
    config = load_config()
    current_teacher_password = config.get("teacher_password", "123")
    
    if message.text == current_teacher_password:
        user_id = message.from_user.id
        user_info = get_user_info(user_id)
        
        if not user_info:
            await message.answer("Сначала нужно зарегистрироваться! Нажмите /start")
            await state.clear()
            return
        
        update_user_role(user_id, "teacher")
        
        global TEACHER_IDS
        TEACHER_IDS = set(get_teachers())
        
        log_user_action(user_id, "Вошел в панель учителя")
        
        await state.clear()
        await message.answer(f"Пароль верный! Добро пожаловать в панель учителя, {user_info.get('first_name')}.")
        await show_teacher_panel(message, user_info)
    else:
        await message.answer("Неверный пароль. Попробуйте снова или нажмите /start")


async def show_teacher_panel(message: Message, user_info=None):
    first_name = user_info.get("first_name", "") if user_info else ""
    
    teacher_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="список учащихся", callback_data="teacher_students")],
        [InlineKeyboardButton(text="расписание уборки", callback_data="cleaning_schedule")],
        [InlineKeyboardButton(text="объявление всем участникам", callback_data="teacher_announcement")],
        [InlineKeyboardButton(text="узнать дату", callback_data="teacher_date")],
        [InlineKeyboardButton(text="добавить важную информацию", callback_data="teacher_add_info")],
        [InlineKeyboardButton(text="выйти из панели учителя", callback_data="teacher_logout")]
    ])
    
    await message.answer(
        f"Панель учителя\n"
        f"Добро пожаловать, {first_name}!\n"
        f"Выберите действие:",
        reply_markup=teacher_keyboard
    )


# ==================== ОБРАБОТЧИКИ ДЛЯ ПАНЕЛИ УЧИТЕЛЯ ====================


@dp.callback_query(lambda c: c.data == "teacher_date")
async def process_teacher_date(callback: CallbackQuery):
    await callback.answer()
    
    russian_date = get_russian_date()
    
    date_info = (
        f"ТЕКУЩАЯ ДАТА И ВРЕМЯ\n\n"
        f"• День недели: {russian_date['weekday'].capitalize()}\n"
        f"• Дата: {russian_date['full']}\n"
        f"• Время: {russian_date['time']}\n"
        f"• Кратко: {russian_date['short']}"
    )
    
    log_user_action(callback.from_user.id, "Посмотрел дату")
    
    await callback.message.answer(date_info)
    user_info = get_user_info(callback.from_user.id)
    await show_teacher_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "teacher_students")
async def process_teacher_students(callback: CallbackQuery):
    await callback.answer()
    
    students_list = get_students()
    
    if len(students_list) == 0:
        await callback.message.answer("Список учащихся пуст")
    else:
        students_info = "СПИСОК УЧАЩИХСЯ:\n\n"
        for i, user_id in enumerate(students_list, 1):
            user_info = get_user_info(user_id)
            if user_info:
                full_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip()
                students_info += f"{i}. {full_name} (ID: {user_id})\n"
            else:
                students_info += f"{i}. ID: {user_id}\n"
        
        log_user_action(callback.from_user.id, "Посмотрел список учащихся")
        
        await callback.message.answer(students_info)
    
    user_info = get_user_info(callback.from_user.id)
    await show_teacher_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "teacher_cleaning")
async def process_teacher_cleaning(callback: CallbackQuery):
    await callback.answer()
    
    cleaning_schedule = load_cleaning_schedule()
    
    cleaning_info = "Расписание уборки:\n\n"
    for day, duty in cleaning_schedule.items():
        cleaning_info += f"• {day}: {duty}\n"
    
    log_user_action(callback.from_user.id, "Посмотрел расписание уборки")
    
    await callback.message.answer(cleaning_info)
    user_info = get_user_info(callback.from_user.id)
    await show_teacher_panel(callback.message, user_info)


@dp.callback_query(lambda c: c.data == "teacher_announcement")
async def process_teacher_announcement_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    
    if callback.from_user.id not in TEACHER_IDS:
        await callback.message.answer("У вас нет прав для отправки сообщений всем участникам!")
        return
    
    await state.set_state(TeacherAnnouncement.waiting_for_announcement)
    await callback.message.answer(
        "Отправка сообщения ВСЕМ пользователям бота\n\n"
        "Введите текст объявления:\n"
        "(или отправьте /cancel для отмены)"
    )


@dp.message(TeacherAnnouncement.waiting_for_announcement)
async def process_teacher_announcement_send(message: Message, state: FSMContext):
    if message.text == "/cancel":
        await state.clear()
        await message.answer("Отправка объявления отменена.")
        user_info = get_user_info(message.from_user.id)
        await show_teacher_panel(message, user_info)
        return
    
    announcement_text = message.text
    user_info = get_user_info(message.from_user.id)
    sender_name = f"{user_info.get('first_name', '')} {user_info.get('last_name', '')}".strip() or "Учитель"
    
    all_users = get_all_users()
    
    if len(all_users) == 0:
        await message.answer("Нет пользователей для рассылки!")
        await state.clear()
        user_info = get_user_info(message.from_user.id)
        await show_teacher_panel(message, user_info)
        return
    
    status_msg = await message.answer(
        f"Начинаю рассылку...\n"
        f"Всего получателей: {len(all_users)}"
    )
    
    log_user_action(message.from_user.id, f"Отправил объявление всем пользователям")
    
    success_count, fail_count, failed_users = await send_broadcast(
        bot=message.bot,
        user_ids=all_users,
        text=announcement_text,
        sender_name=sender_name,
        sender_role="teacher",
        exclude_self=message.from_user.id
    )
    
    await status_msg.delete()
    
    report = (
        f"Рассылка завершена!\n\n"
        f"Статистика:\n"
        f"• Успешно: {success_count}\n"
        f"• Ошибок: {fail_count}\n"
        f"• Всего: {len(all_users)}\n"
        f"• Пропущено (вы): 1\n\n"
        f"Текст:\n{announcement_text}"
    )
    
    if fail_count > 0:
        report += f"\n\nОшибки отправки:\n"
        for uid in failed_users[:5]:
            user_info_failed = get_user_info(uid)
            if user_info_failed:
                name = f"{user_info_failed.get('first_name', '')} {user_info_failed.get('last_name', '')}".strip()
                report += f"• {name} (ID: {uid})\n"
            else:
                report += f"• ID: {uid}\n"
        if len(failed_users) > 5:
            report += f"• ... и еще {len(failed_users) - 5}"
    
    await message.answer(report)
    
    await state.clear()
    user_info = get_user_info(message.from_user.id)
    await show_teacher_panel(message, user_info)


# Выход из панели учителя
@dp.callback_query(lambda c: c.data == "teacher_logout")
async def process_teacher_logout(callback: CallbackQuery):
    await callback.answer()
    
    log_user_action(callback.from_user.id, "Вышел из панели учителя")
    
    await callback.message.answer("Вы вышли из панели учителя.")
    user_info = get_user_info(callback.from_user.id)
    await show_main_menu(callback.message, user_info)


# ==================== ЗАПУСК БОТА ====================


async def main() -> None:
    """Основная функция запуска бота"""
    print("=" * 70)
    print("ЗАПУСК БОТА")
    print("=" * 70)
    print(f"Бот: {BOT_NAME}")
    print(f"Версия: {BOT_VERSION}")
    print(f"Время запуска: {datetime.now().strftime('%d.%m.%Y %H:%M:%S')}")
    print(f"Токен: {TOKEN[:10]}...{TOKEN[-5:]}")
    print("-" * 70)
    
    print("ЗАГРУЗКА ДАННЫХ ИЗ JSON ФАЙЛА...")
    data = load_users()
    
    total_users = len(data.get("users", []))
    total_students = len(data.get("students", []))
    total_teachers = len(data.get("teachers", []))
    total_admins = len(data.get("admins", []))
    
    print(f"Всего пользователей: {total_users}")
    print(f"Учеников: {total_students}")
    print(f"Учителей: {total_teachers}")
    print(f"Администраторов: {total_admins}")
    print("-" * 70)
    
    if total_admins > 0:
        print("АДМИНИСТРАТОРЫ:")
        admins_list = data.get("admins", [])
        for i, admin_id in enumerate(admins_list, 1):
            admin_info = get_user_info(admin_id)
            if admin_info:
                admin_name = f"{admin_info.get('first_name', '')} {admin_info.get('last_name', '')}".strip()
                print(f"  {i}. ID: {admin_id} | Имя: {admin_name}")
            else:
                print(f"  {i}. ID: {admin_id} | Имя: не найдено")
    else:
        print("АДМИНИСТРАТОРЫ: нет")
    print("-" * 70)
    
    if total_teachers > 0:
        print("УЧИТЕЛЯ:")
        teachers_list = data.get("teachers", [])
        for i, teacher_id in enumerate(teachers_list, 1):
            teacher_info = get_user_info(teacher_id)
            if teacher_info:
                teacher_name = f"{teacher_info.get('first_name', '')} {teacher_info.get('last_name', '')}".strip()
                print(f"  {i}. ID: {teacher_id} | Имя: {teacher_name}")
            else:
                print(f"  {i}. ID: {teacher_id} | Имя: не найдено")
    else:
        print("УЧИТЕЛЯ: нет")
    print("-" * 70)
    
    if total_students > 0:
        print("УЧЕНИКИ:")
        students_list = data.get("students", [])
        display_count = min(10, total_students)
        for i, student_id in enumerate(students_list[:display_count], 1):
            student_info = get_user_info(student_id)
            if student_info:
                student_name = f"{student_info.get('first_name', '')} {student_info.get('last_name', '')}".strip()
                print(f"  {i}. ID: {student_id} | Имя: {student_name}")
            else:
                print(f"  {i}. ID: {student_id} | Имя: не найдено")
        
        if total_students > 10:
            print(f"  ... и еще {total_students - 10} учеников")
    else:
        print("УЧЕНИКИ: нет")
    print("=" * 70)
    
    global STUDENT_IDS, TEACHER_IDS, ADMIN_IDS
    STUDENT_IDS = set(get_students())
    TEACHER_IDS = set(get_teachers())
    ADMIN_IDS = set(get_admins())
    
    print("ЗАПУСК БОТА...")
    print("-" * 70)
    
    try:
        bot = Bot(token=TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
        print("Бот успешно инициализирован")
        
        bot_info = await bot.get_me()
        print(f"Бот @{bot_info.username} запущен и готов к работе")
        print("=" * 70)
        print("ОЖИДАНИЕ СООБЩЕНИЙ...")
        print("=" * 70)
        
        await dp.start_polling(bot)
    except Exception as e:
        print(f"ОШИБКА ЗАПУСКА: {e}")
        print("=" * 70)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n" + "=" * 70)
        print("Бот остановлен пользователем")
        print("=" * 70)
    except Exception as e:
        print("\n" + "=" * 70)
        print(f"КРИТИЧЕСКАЯ ОШИБКА: {e}")
        print("=" * 70)