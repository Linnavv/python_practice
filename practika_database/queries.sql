-- Практическая работа № 2
-- Перевод ORM-запросов в SQL
-- Вариант 43334

-- 1. Вывести все книги Карамзина
SELECT id, title
FROM library.books
WHERE author = 'Карамзин'
ORDER BY id;
SELECT id, title
FROM library.books
WHERE author = 'Карамзин'
ORDER BY id;

-- 2. Пять книг по алфавиту
SELECT id, title
FROM library.books
ORDER BY title ASC, id ASC
LIMIT 5;


-- 3. Рассказы и количество доступных экземпляров
SELECT
    b.id,
    b.title,
    c.available_copies
FROM library.books AS b
JOIN library.copies AS c
    ON b.id = c.book_id
WHERE b.genre = 'рассказ'
ORDER BY b.id;


-- 4. Количество книг с доступными экземплярами
SELECT COUNT(*)
FROM library.copies
WHERE available_copies > 0;