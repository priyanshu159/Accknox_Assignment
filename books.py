"""Fetch books from a REST API, store them in SQLite and print them."""
import sqlite3
import sys

import requests

API_URL = "https://openlibrary.org/search.json?q=python&limit=10&fields=title,author_name,first_publish_year"


def fetch_books(url=API_URL):
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    books = []
    for item in response.json().get("docs", []):
        if not item.get("title"):
            continue
        authors = ", ".join(item.get("author_name", [])) or "Unknown"
        books.append((item["title"], authors, item.get("first_publish_year")))
    return books


def save_books(conn, books):
    conn.execute("""CREATE TABLE IF NOT EXISTS books (
        title TEXT NOT NULL, author TEXT NOT NULL, year INTEGER,
        UNIQUE (title, author))""")
    with conn:  # commits on success, rolls back on error
        conn.executemany("INSERT OR IGNORE INTO books VALUES (?, ?, ?)", books)


def show_books(conn):
    for title, author, year in conn.execute("SELECT * FROM books ORDER BY year"):
        print(f"{year or 'n/a'} | {title} | {author}")


def main():
    try:
        books = fetch_books()
    except (requests.RequestException, ValueError) as err:
        sys.exit(f"Could not fetch books: {err}")
    conn = sqlite3.connect("books.db")
    save_books(conn, books)
    show_books(conn)
    conn.close()


if __name__ == "__main__":
    main()
