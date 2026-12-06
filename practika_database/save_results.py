"""Сохраняет результаты пяти заданий в локальную базу SQLite."""

import os
import json
import sqlite3
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import Book, BookCopy, BookSelection


BASE_DIR = Path(__file__).resolve().parent
SQLITE_PATH = BASE_DIR / "results.sqlite3"


def collect_results():
    """Получает результаты пяти заданий из PostgreSQL."""

    # Задание 1. Книги Карамзина
    books_karamzin = Book.objects.filter(
        author="Карамзин"
    ).order_by("id")

    result_1 = [
        {"id": book.id, "title": book.title}
        for book in books_karamzin
    ]

    # Задание 2. Пять книг по алфавиту
    books_alphabet = Book.objects.all().order_by(
        "title", "id"
    )[:5]

    result_2 = [
        {"id": book.id, "title": book.title}
        for book in books_alphabet
    ]

    # Задание 3. Рассказы и количество экземпляров
    stories = BookCopy.objects.filter(
        book__genre="рассказ"
    ).select_related("book").order_by("book_id")

    result_3 = [
        {
            "id": copy.book_id,
            "title": copy.book.title,
            "available_copies": copy.available_copies,
        }
        for copy in stories
    ]

    # Задание 4. Количество книг с доступными экземплярами
    result_4 = BookCopy.objects.filter(
        available_copies__gt=0
    ).count()

    # Задание 5. Книги из личной подборки
    selected_ids = BookSelection.objects.filter(
        book_id__in=[13, 15, 26]
    ).values_list("book_id", flat=True)

    selected_books = Book.objects.filter(
        id__in=selected_ids
    ).order_by("id")

    result_5 = [
        {"id": book.id, "title": book.title}
        for book in selected_books
    ]

    return {
        1: result_1,
        2: result_2,
        3: result_3,
        4: result_4,
        5: result_5,
    }


def save_results(results):
    """Создаёт таблицу и сохраняет пять результатов в SQLite."""

    with sqlite3.connect(SQLITE_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS results (
                task_no INTEGER PRIMARY KEY,
                result_json TEXT NOT NULL
            )
        """)

        for task_no, result in results.items():
            result_json = json.dumps(
                result,
                ensure_ascii=False,
                indent=2
            )

            cursor.execute("""
                INSERT INTO results (task_no, result_json)
                VALUES (?, ?)
                ON CONFLICT(task_no)
                DO UPDATE SET result_json = excluded.result_json
            """, (task_no, result_json))

        connection.commit()

    print("\nРезультаты сохранены в SQLite.")
    print("Файл:", SQLITE_PATH.name)


def read_results():
    """Повторно открывает SQLite и выводит сохранённые данные."""

    with sqlite3.connect(SQLITE_PATH) as connection:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT task_no, result_json
            FROM results
            ORDER BY task_no
        """)

        rows = cursor.fetchall()

    print("\n=== СОХРАНЁННЫЕ РЕЗУЛЬТАТЫ ===")

    for task_no, result_json in rows:
        result = json.loads(result_json)

        print(f"\nЗАДАНИЕ {task_no}:")
        print(json.dumps(
            result,
            ensure_ascii=False,
            indent=2
        ))


def main():
    """Запускает сбор, сохранение и чтение результатов."""

    print("=== СОХРАНЕНИЕ РЕЗУЛЬТАТОВ В SQLITE ===")

    results = collect_results()
    save_results(results)
    read_results()


if __name__ == "__main__":
    main()
