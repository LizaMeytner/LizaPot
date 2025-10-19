from kivy.app import App
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.lang import Builder
from kivy.properties import ObjectProperty
from kivy.uix.popup import Popup
from kivy.uix.label import Label
import logging

# Настройка логирования
logging.basicConfig(level=logging.DEBUG, format='%(levelname)s - %(message)s')

try:
    Builder.load_file('ui/login_screen.kv')
    Builder.load_file('ui/lobby_screen.kv')
    Builder.load_file('ui/slot_screen.kv')
    logging.info("KV files loaded successfully")
except Exception as e:
    logging.error(f"Error loading KV files: {e}")

from core.user_manager import UserManager
from games.slot_machine.slot_game import SlotMachine


class LoginScreen(Screen):
    username_input = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.user_manager = UserManager()
        logging.debug("LoginScreen initialized")

    def try_login(self):
        username = self.username_input.text.strip()
        logging.debug(f"Trying login with username: {username}")

        if not username:
            self.show_error("Введите имя пользователя")
            return

        try:
            # Пытаемся войти или зарегистрировать
            if self.user_manager.login_user(username) or self.user_manager.register_user(username):
                logging.debug(f"User {username} logged in successfully")
                self.manager.current = 'lobby'
                lobby = self.manager.get_screen('lobby')
                lobby.user_manager = self.user_manager
                lobby.update_display()
            else:
                self.show_error("Ошибка входа/регистрации")
        except Exception as e:
            logging.error(f"Login error: {e}")
            self.show_error(f"Ошибка: {str(e)}")

    def show_error(self, message):
        popup = Popup(title='Ошибка',
                      content=Label(text=message),
                      size_hint=(0.7, 0.3))
        popup.open()


class LobbyScreen(Screen):
    user_manager = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.games = {}
        logging.debug("LobbyScreen initialized")

    def on_enter(self):
        logging.debug("LobbyScreen entered")
        self.load_games()
        self.update_display()

    def load_games(self):
        try:
            logging.debug("Loading games...")
            # Регистрируем игры
            if self.user_manager:
                self.games["Slot Machine"] = SlotMachine(self.user_manager)
                logging.debug(f"Games loaded: {list(self.games.keys())}")
            else:
                logging.error("UserManager not set in LobbyScreen")
        except Exception as e:
            logging.error(f"Error loading games: {e}")

    def update_display(self):
        if self.user_manager and self.user_manager.current_user:
            balance = self.user_manager.current_user['balance']
            self.ids.balance_label.text = f'Баланс: {balance}'
            logging.debug(f"Balance updated: {balance}")
        else:
            logging.error("No current user for display update")

    def play_game(self, game_name):
        logging.debug(f"Attempting to play game: {game_name}")
        try:
            if game_name in self.games:
                logging.debug(f"Game {game_name} found, loading...")
                game_screen = self.manager.get_screen('game')
                game_screen.load_game(self.games[game_name])
                self.manager.current = 'game'
                logging.debug("Switched to game screen")
            else:
                logging.error(f"Game {game_name} not found in games: {list(self.games.keys())}")
                self.show_error(f"Игра '{game_name}' не найдена")
        except Exception as e:
            logging.error(f"Error starting game: {e}")
            self.show_error(f"Ошибка запуска игры: {str(e)}")

    def add_balance(self):
        try:
            if self.user_manager and self.user_manager.current_user:
                success = self.user_manager.update_balance(100)
                if success:
                    self.update_display()
                    self.show_message("Баланс пополнен на 100")
                else:
                    self.show_error("Ошибка пополнения баланса")
        except Exception as e:
            logging.error(f"Error adding balance: {e}")
            self.show_error(f"Ошибка: {str(e)}")

    def show_error(self, message):
        popup = Popup(title='Ошибка',
                      content=Label(text=message),
                      size_hint=(0.7, 0.3))
        popup.open()

    def show_message(self, message):
        popup = Popup(title='Успех',
                      content=Label(text=message),
                      size_hint=(0.7, 0.3))
        popup.open()


class GameScreen(Screen):
    game_layout = ObjectProperty(None)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        logging.debug("GameScreen initialized")

    def on_enter(self):
        logging.debug("GameScreen entered")
        # Убедимся что game_layout инициализирован
        if not self.game_layout and hasattr(self, 'ids') and 'game_layout' in self.ids:
            self.game_layout = self.ids.game_layout
            logging.debug("GameLayout initialized from ids")

    def load_game(self, game):
        try:
            logging.debug(f"Loading game: {game.name}")

            if not self.game_layout:
                if hasattr(self, 'ids') and 'game_layout' in self.ids:
                    self.game_layout = self.ids.game_layout
                    logging.debug("GameLayout set from ids")
                else:
                    logging.error("GameLayout not found in ids")
                    return

            self.game_layout.clear_widgets()
            logging.debug("GameLayout cleared")

            game_widget = game.get_game_widget()
            logging.debug("Game widget created")

            self.game_layout.add_widget(game_widget)
            logging.debug("Game widget added to layout")

        except Exception as e:
            logging.error(f"Error loading game widget: {e}")
            # Создаем простой виджет с ошибкой
            from kivy.uix.label import Label
            error_label = Label(text=f"Ошибка загрузки игры: {str(e)}")
            if self.game_layout:
                self.game_layout.add_widget(error_label)


class GameApp(App):
    def build(self):
        try:
            logging.debug("Building application...")
            sm = ScreenManager()
            sm.add_widget(LoginScreen(name='login'))
            sm.add_widget(LobbyScreen(name='lobby'))
            sm.add_widget(GameScreen(name='game'))
            logging.debug("Screens added to manager")
            return sm
        except Exception as e:
            logging.error(f"Error building app: {e}")
            from kivy.uix.label import Label
            return Label(text=f"Error: {str(e)}")


if __name__ == '__main__':
    logging.debug("Starting application...")
    GameApp().run()