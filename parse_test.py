import json
import asyncio


def load_fake_response(path: str = "fake_response.json") -> dict:
    """Читает JSON-файл и возвращает словарь."""
    # Открываем файл для чтения
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)  # json.load читает из файла, json.loads — из строки


def get_lessons_for_date(response: dict, date: str) -> list:
    """
    Извлекает уроки за конкретную дату из ответа API.

    response — полный словарь ответа (вся структура {"data": {"rasp": [...]}})
    date     — строка "YYYY-MM-DD", например "2025-09-01"
    """
    # Безопасно достаём список уроков
    # Если ключа "data" нет → возвращаем {} (пустой словарь)
    # Если ключа "rasp" нет → возвращаем [] (пустой список)
    all_lessons = response.get("data", {}).get("rasp", [])

    # Фильтруем: берём только те уроки, чья дата совпадает с нужной
    result = []
    for lesson in all_lessons:
        # "дата" выглядит как "2025-09-01T00:00:00"
        # Берём первые 10 символов: [:10] → "2025-09-01"
        lesson_date = str(lesson.get("дата", ""))[:10]

        if lesson_date == date:
            result.append(lesson)

    # Сортируем по времени начала (чтобы порядок был правильный)
    result.sort(key=lambda x: x.get("начало", ""))

    return result


def format_day(date: str, lessons: list) -> str:
    """
    Форматирует список уроков в текст для Telegram.
    Использует Markdown: **жирный** текст.
    """
    # Заголовок
    lines = [f"📅 **Расписание на {date}**"]

    # Если уроков нет — коротко сообщаем
    if not lessons:
        lines.append("🎉 Занятий нет!")
        return "\n".join(lines)

    # Перебираем уроки
    for i, lesson in enumerate(lessons, start=1):
        # Извлекаем нужные поля
        # .get("ключ", "") — если поле отсутствует, берём пустую строку
        start   = lesson.get("начало", "")
        end     = lesson.get("конец", "")
        subject = lesson.get("дисциплина", "")
        teacher = lesson.get("преподаватель", "")
        room    = lesson.get("аудитория", "")

        subgroup    = lesson.get("номерПодгруппы")   # может быть None или 0
        replacement = lesson.get("замена", False)   # True/False

        # Текст подгруппы — показываем только если она задана и не равна 0
        if subgroup and int(subgroup) != 0:
            sg_text = f" (п/г {subgroup})"
        else:
            sg_text = ""

        # Пометка о замене
        repl_text = " ⚠️ ЗАМЕНА" if replacement else ""

        # Собираем строку занятия
        # Первая строка: время + название предмета
        lines.append(f"{i}) {start}–{end}  **{subject}**{sg_text}{repl_text}")

        # Вторая строка: преподаватель + аудитория
        # .rstrip() убирает пробелы в конце если аудитория пустая
        lines.append(f"   👤 {teacher}  🚪 {room}".rstrip())

    # Объединяем все строки через перенос
    return "\n".join(lines)


def format_days_separator(days: list[tuple]) -> str:
    """
    Форматирует несколько дней с разделителями между ними.
    days — список кортежей (дата, список_уроков)
    """
    parts = []
    for date, lessons in days:
        parts.append(format_day(date, lessons))
        parts.append("━━━━━━━━━━━━━━━━")  # разделитель

    # Убираем последний разделитель (он лишний)
    if parts:
        parts.pop()

    return "\n".join(parts)

if __name__ == "__main__":
    print("=" * 40)
    print("Тест парсинга fake_response.json")
    print("=" * 40)

    # Шаг 1: Загружаем файл
    response = load_fake_response()
    print(f"\n✅ Файл загружен. Ключи: {list(response.keys())}")

    all_lessons = response.get("data", {}).get("rasp", [])
    print(f"Всего уроков в файле: {len(all_lessons)}")

    # Шаг 2: Извлекаем уроки за конкретный день
    date1 = "2025-09-01"
    date2 = "2025-09-02"

    lessons1 = get_lessons_for_date(response, date1)
    lessons2 = get_lessons_for_date(response, date2)

    print(f"\nУроков за {date1}: {len(lessons1)}")
    print(f"Уроков за {date2}: {len(lessons2)}")

    # Шаг 3: Форматируем и выводим
    print("\n" + "─" * 40)
    print("Вывод для Telegram (как увидит пользователь):")
    print("─" * 40)

    # Один день
    print(format_day(date1, lessons1))

    print()  # пустая строка между днями

    # Несколько дней сразу (для команды /week)
    week = [(date1, lessons1), (date2, lessons2)]
    print(format_days_separator(week))