import logging
from core.database import Database


class UserManager:
    def __init__(self):
        self.db = Database()
        self.current_user = None

    def register_user(self, username):
        try:
            username = username.strip()
            if not username:
                return False

            # Проверяем, существует ли пользователь
            check_query = "SELECT id FROM users WHERE username = ?"
            existing_user = self.db.fetch_one(check_query, (username,))

            if existing_user:
                logging.info(f"User {username} already exists, logging in")
                return self.login_user(username)

            # Создаем нового пользователя
            query = "INSERT INTO users (username, balance) VALUES (?, 100.00)"
            result = self.db.execute_query(query, (username,))

            if result:
                logging.info(f"User {username} registered successfully")
                return self.login_user(username)
            return False
        except Exception as e:
            logging.error(f"Error registering user: {e}")
            return False

    def login_user(self, username):
        try:
            username = username.strip()
            if not username:
                return False

            query = "SELECT id, username, balance FROM users WHERE username = ?"
            user_data = self.db.fetch_one(query, (username,))

            if user_data:
                self.current_user = {
                    'id': user_data[0],
                    'username': user_data[1],
                    'balance': float(user_data[2])
                }
                logging.info(f"User {username} logged in successfully")
                return True
            return False
        except Exception as e:
            logging.error(f"Error logging in user: {e}")
            return False

    def update_balance(self, amount):
        if not self.current_user:
            return False

        try:
            new_balance = self.current_user['balance'] + amount
            query = "UPDATE users SET balance = ? WHERE id = ?"
            result = self.db.execute_query(query, (new_balance, self.current_user['id']))

            if result:
                self.current_user['balance'] = new_balance
                return True
            return False
        except Exception as e:
            logging.error(f"Error updating balance: {e}")
            return False

    def add_game_history(self, game_type, bet_amount, win_amount, result):
        if not self.current_user:
            return False

        try:
            query = """
                    INSERT INTO game_history (user_id, game_type, bet_amount, win_amount, result)
                    VALUES (?, ?, ?, ?, ?) \
                    """
            return self.db.execute_query(query, (
                self.current_user['id'], game_type, bet_amount, win_amount, result
            ))
        except Exception as e:
            logging.error(f"Error adding game history: {e}")
            return None