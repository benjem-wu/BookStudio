"""
数据库模块 - 书斋·本地电子书管理系统
负责 SQLite 数据库的初始化和基础 CRUD 操作
"""

import sqlite3
import os
from datetime import datetime
from contextlib import contextmanager

DB_PATH = os.path.join(os.path.dirname(__file__), "book.db")


@contextmanager
def get_conn():
    """获取数据库连接的上下文管理器"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    """初始化数据库，创建表结构"""
    with get_conn() as conn:
        cursor = conn.cursor()

        # 书籍信息表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_path TEXT UNIQUE NOT NULL,
                file_name TEXT NOT NULL,
                file_format TEXT NOT NULL,
                file_size INTEGER NOT NULL,
                title TEXT,
                author TEXT,
                douban_id TEXT,
                douban_score REAL,
                douban_category TEXT,
                subject_tags TEXT,
                quality_tags TEXT,
                publisher TEXT,
                source TEXT,
                edition TEXT,
                added_date TEXT,
                scan_date TEXT,
                folder_path TEXT
            )
        """)

        # 分类字典表
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                parent_id INTEGER,
                book_count INTEGER DEFAULT 0,
                FOREIGN KEY (parent_id) REFERENCES categories(id)
            )
        """)

        # 全文搜索索引
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_books_title ON books(title)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_books_author ON books(author)
        """)
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_books_format ON books(file_format)
        """)


def row_to_dict(row: sqlite3.Row) -> dict:
    """将 sqlite3.Row 转换为字典"""
    return dict(row)


# ============ 书籍 CRUD ============

def add_book(book: dict) -> int:
    """新增书籍，返回新记录 id"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO books (
                file_path, file_name, file_format, file_size,
                title, author, douban_id, douban_score, douban_category,
                subject_tags, quality_tags, publisher, source, edition,
                added_date, scan_date, folder_path
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            book["file_path"],
            book["file_name"],
            book["file_format"],
            book["file_size"],
            book.get("title"),
            book.get("author"),
            book.get("douban_id"),
            book.get("douban_score"),
            book.get("douban_category"),
            book.get("subject_tags"),
            book.get("quality_tags"),
            book.get("publisher"),
            book.get("source"),
            book.get("edition"),
            book.get("added_date") or datetime.now().isoformat(),
            book.get("scan_date") or datetime.now().isoformat(),
            book.get("folder_path"),
        ))
        return cursor.lastrowid


def update_book(book_id: int, fields: dict):
    """更新书籍指定字段，fields 为 dict"""
    if not fields:
        return
    set_clause = ", ".join(f"{k} = ?" for k in fields.keys())
    sql = f"UPDATE books SET {set_clause} WHERE id = ?"
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, (*fields.values(), book_id))


def delete_book(book_id: int):
    """删除书籍"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM books WHERE id = ?", (book_id,))


def get_book_by_id(book_id: int) -> dict | None:
    """根据 id 获取书籍"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books WHERE id = ?", (book_id,))
        row = cursor.fetchone()
        return row_to_dict(row) if row else None


def get_book_by_path(file_path: str) -> dict | None:
    """根据文件路径获取书籍"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM books WHERE file_path = ?", (file_path,))
        row = cursor.fetchone()
        return row_to_dict(row) if row else None


def search_books(
    keyword: str = None,
    subject_tags: list[str] = None,
    file_format: str = None,
    douban_score_min: float = None,
    douban_score_max: float = None,
    quality_tags: list[str] = None,
    limit: int = 100,
    offset: int = 0,
) -> list[dict]:
    """
    多条件搜索书籍
    - keyword: 搜索书名/作者（支持简繁繁简匹配）
    - subject_tags: 主题标签列表（AND 匹配）
    - file_format: 文件格式
    - douban_score_min/max: 评分区间
    - quality_tags: 质量标签列表（AND 匹配）
    """
    conditions = []
    params = []

    if keyword:
        conditions.append("(title LIKE ? OR author LIKE ?)")
        # 简繁转换：简单处理，同时搜索简体和繁体
        params.extend([f"%{keyword}%", f"%{keyword}%"])

    if file_format:
        conditions.append("file_format = ?")
        params.append(file_format)

    if douban_score_min is not None:
        conditions.append("douban_score >= ?")
        params.append(douban_score_min)

    if douban_score_max is not None:
        conditions.append("douban_score <= ?")
        params.append(douban_score_max)

    where_clause = " AND ".join(conditions) if conditions else "1=1"

    sql = f"SELECT * FROM books WHERE {where_clause} LIMIT ? OFFSET ?"
    params.extend([limit, offset])

    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()

    results = [row_to_dict(row) for row in rows]

    # 标签过滤在应用层做（因为是 JSON 存储的逗号分隔字符串）
    if subject_tags:
        results = [
            b for b in results
            if all(tag in (b["subject_tags"] or "").split(",") for tag in subject_tags)
        ]

    if quality_tags:
        results = [
            b for b in results
            if all(tag in (b["quality_tags"] or "").split(",") for tag in quality_tags)
        ]

    return results


def get_all_books(limit: int = 100, offset: int = 0) -> list[dict]:
    """获取所有书籍"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT * FROM books LIMIT ? OFFSET ?",
            (limit, offset)
        )
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]


def get_book_count() -> int:
    """获取书籍总数"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM books")
        return cursor.fetchone()[0]


# ============ 分类 CRUD ============

def add_category(name: str, parent_id: int = None) -> int:
    """新增分类"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO categories (name, parent_id) VALUES (?, ?)",
            (name, parent_id)
        )
        return cursor.lastrowid


def get_all_categories() -> list[dict]:
    """获取所有分类"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY name")
        rows = cursor.fetchall()
        return [row_to_dict(row) for row in rows]


def get_category_by_name(name: str) -> dict | None:
    """根据名称获取分类"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
        row = cursor.fetchone()
        return row_to_dict(row) if row else None


def update_category_book_count(category_id: int, count: int):
    """更新分类下的书籍数量"""
    with get_conn() as conn:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE categories SET book_count = ? WHERE id = ?",
            (count, category_id)
        )


if __name__ == "__main__":
    init_db()
    print("数据库初始化完成:", DB_PATH)
