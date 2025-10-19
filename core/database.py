import sqlite3
import logging
import os


class Database:
    def __init__(self):
        self.connection = None
        self.db_path = "game_app.db"
        self.connect()

    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_path)
            logging.info("Connected to SQLite database")
            self.create_tables()
        except Exception as e:
            logging.error(f"Error connecting to SQLite: {e}")

    def create_tables(self):
        try:
            cursor = self.connection.cursor()

            # Таблица пользователей
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS users
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               username
                               TEXT
                               UNIQUE
                               NOT
                               NULL,
                               balance
                               REAL
                               DEFAULT
                               100.00,
                               created_at
                               TIMESTAMP
                               DEFAULT
                               CURRENT_TIMESTAMP
                           )
                           ''')

            # Таблица истории игр
            cursor.execute('''
                           CREATE TABLE IF NOT EXISTS game_history
                           (
                               id
                               INTEGER
                               PRIMARY
                               KEY
                               AUTOINCREMENT,
                               user_id
                               INTEGER,
                               game_type
                               TEXT,
                               bet_amount
                               REAL,
                               win_amount
                               REAL,
                               result
                               TEXT,
                               played_at
                               TIMESTAMP
                               DEFAULT
                               CURRENT_TIMESTAMP,
                               FOREIGN
                               KEY
                           (
                               user_id
                           ) REFERENCES users
                           (
                               id
                           )
                               )
                           ''')

            self.connection.commit()
            logging.info("Tables created successfully")
        except Exception as e:
            logging.error(f"Error creating tables: {e}")

    def execute_query(self, query, params=None):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            self.connection.commit()
            return cursor
        except Exception as e:
            logging.error(f"Error executing query: {e}")
            return None

    def fetch_one(self, query, params=None):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchone()
        except Exception as e:
            logging.error(f"Error fetching one: {e}")
            return None

    def fetch_all(self, query, params=None):
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params or ())
            return cursor.fetchall()
        except Exception as e:
            logging.error(f"Error fetching all: {e}")
            return []