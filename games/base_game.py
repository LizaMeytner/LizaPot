from abc import ABC, abstractmethod


class BaseGame(ABC):
    def __init__(self, user_manager):
        self.user_manager = user_manager
        self.name = "Base Game"

    @abstractmethod
    def play(self, bet_amount):
        pass

    @abstractmethod
    def get_game_widget(self):
        pass