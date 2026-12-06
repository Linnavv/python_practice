"""Задания по работе с учебной базой данных."""

import os
from pathlib import Path

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from library.models import Book, BookCopy, BookSelection


def task_1():
    """Выводит ID и названия книг Карамзина."""
    print("\n=== ЗАДАНИЕ 1. КНИГИ КАРАМЗИНА ===")

    books = Book.objects.filter(author="Карамзин").order_by("id")

    for book in books:
        print(f"ID: {book.id} | Название: {book.title}")


def task_2():
    """Выводит пять книг по алфавиту от А до Я."""
    print("\n=== ЗАДАНИЕ 2. ПЯТЬ КНИГ ПО АЛФАВИТУ ===")

    books = Book.objects.all().order_by("title", "id")[:5]

    for book in books:
        print(f"ID: {book.id} | Название: {book.title}")


def task_3():
    """Выводит рассказы и количество доступных экземпляров."""
    print("\n=== ЗАДАНИЕ 3. НАЛИЧИЕ РАССКАЗОВ ===")

    copies = BookCopy.objects.filter(
        book__genre="рассказ"
    ).select_related("book").order_by("book_id")

    for copy in copies:
        print(
            f"ID: {copy.book_id} | "
            f"Название: {copy.book.title} | "
            f"Доступно экземпляров: {copy.available_copies}"
        )


def task_4():
    """Считает книги, у которых есть доступные экземпляры."""
    print("\n=== ЗАДАНИЕ 4. КОЛИЧЕСТВО ДОСТУПНЫХ КНИГ ===")

    count = BookCopy.objects.filter(
        available_copies__gt=0
    ).count()

    print("Количество книг с доступными экземплярами:", count)


def task_5():
    """Добавляет три книги в личную подборку и сохраняет SQL."""
    print("\n=== ЗАДАНИЕ 5. ЛИЧНАЯ ПОДБОРКА ===")

    selected_ids = [13, 15, 26]

    existing_ids = set(
        BookSelection.objects.filter(
            book_id__in=selected_ids
        ).values_list("book_id", flat=True)
    )

    new_ids = [
        book_id
        for book_id in selected_ids
        if book_id not in existing_ids
    ]

    if new_ids:
        BookSelection.objects.bulk_create(
            [
                BookSelection(book_id=book_id)
                for book_id in new_ids
            ],
            ignore_conflicts=True,
        )

    sql = """INSERT INTO book_selection (book_id)
VALUES
    (13),
    (15),
    (26)
ON CONFLICT (book_id) DO NOTHING;
"""

    file_path = Path(__file__).resolve().parent / "task5.txt"
    file_path.write_text(sql, encoding="utf-8")

    print("Книги в личной подборке:")

    selected_books = Book.objects.filter(
        id__in=selected_ids
    ).order_by("id")

    for book in selected_books:
        print(f"ID: {book.id} | Название: {book.title}")

    print(f"\nДобавлено новых книг: {len(new_ids)}")
    print(f"SQL сохранён в файл: {file_path.name}")


def main():
    """Запускает задания по варианту."""
    print("Книг в общем каталоге:", Book.objects.count())

    task_1()
    task_2()
    task_3()
    task_4()
    task_5()


if __name__ == "__main__":
    main()
