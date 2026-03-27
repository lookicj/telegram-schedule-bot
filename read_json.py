# read_json.py
import json  # встроенный модуль Python, устанавливать не нужно
with open("fake_response.json", "r", encoding="utf-8") as f:
    data = json.load(f)  # преобразует текст JSON → словарь Python

# Посмотрим что получилось
print("Тип data:", type(data)) # <class 'dict'>
print("Ключи верхнего уровня:", list(data.keys()))  # ['data']

# Используем .get() — безопаснее чем data["data"], не упадёт если ключа нет
rasp_items = data.get("data", {}).get("rasp", [])

print(f"\nВсего уроков в ответе: {len(rasp_items)}")

first = rasp_items[0]
print("\nПервый урок (сырые данные):")
print(first)

# Обращаемся к конкретным полям
print("\nИзвлечённые поля:")
print("Дата (сырая):  ", first["дата"]) # "2025-09-01T00:00:00"
print("Дата (чистая): ", first["дата"][:10]) # "2025-09-01" — берём первые 10 символов
print("Начало:        ", first["начало"]) # "08:00"
print("Дисциплина:    ", first["дисциплина"]) # "Математика"
print("Замена:        ", first["замена"])
# Нам нужны только уроки за конкретную дату.

target_date = "2025-09-01"  # дата которую ищем

lessons_today = []  # пустой список — будем заполнять

for lesson in rasp_items:
    # Берём первые 10 символов из "2025-09-01T00:00:00" → "2025-09-01"
    lesson_date = lesson["дата"][:10]

    if lesson_date == target_date:
        lessons_today.append(lesson)  # добавляем подходящий урок в список

print(f"\nУроков за {target_date}: {len(lessons_today)}")

for lesson in lessons_today:
    subgroup = lesson["номерПодгруппы"]
    # Показываем подгруппу только если она не равна 0 (0 = вся группа)
    if subgroup and subgroup != 0:
        sg_text = f" (п/г {subgroup})"
    else:
        sg_text = ""

    print(f"  {lesson['начало']}–{lesson['конец']}  {lesson['дисциплина']}{sg_text}")
    # Telegram поддерживает Markdown: **жирный**, _курсив_

def format_schedule(date: str, lessons: list) -> str:
    """
    Принимает дату (строка) и список уроков (список словарей).
    Возвращает красиво оформленную строку для отправки в Telegram.
    """
    # Заголовок с датой
    result = f"📅 **Расписание на {date}**\n"
    result += "─" * 20 + "\n"  # разделитель

    if len(lessons) == 0:
        result += "🎉 Занятий нет!"
        return result

    # Перебираем уроки — enumerate даёт номер (начиная с 1) и сам элемент
    for i, lesson in enumerate(lessons, start=1):
        start  = lesson["начало"]
        end    = lesson["конец"]
        subject = lesson["дисциплина"]
        teacher = lesson["преподаватель"]
        room    = lesson["аудитория"]
        subgroup = lesson["номерПодгруппы"]
        is_replacement = lesson["замена"]  # True или False

        # Подгруппа — показываем только если не 0
        sg = f" (п/г {subgroup})" if subgroup and subgroup != 0 else ""

        # Пометка о замене
        replacement_mark = " ⚠️ ЗАМЕНА" if is_replacement else ""

        # Строка с временем и названием предмета
        result += f"{i}) {start}–{end}  **{subject}**{sg}{replacement_mark}\n"

        # Строка с преподавателем и аудиторией
        result += f"   👤 {teacher}  🚪 {room}\n"

    return result


# Тестируем функцию
text = format_schedule(target_date, lessons_today)
print("\n" + "=" * 30)
print("Итоговый текст для бота:")
print("=" * 30)
print(text)