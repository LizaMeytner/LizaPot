import random
from games.base_game import BaseGame


class SlotMachine(BaseGame):
    def __init__(self, user_manager):
        super().__init__(user_manager)
        self.name = "Slot Machine"
        # Используем символы для логики, но отображаем как эмодзи
        self.symbols = ['C', 'L', 'O', 'G', 'B', 'D', '7']
        self.payouts = {
            ('7', '7', '7'): 10,
            ('D', 'D', 'D'): 5,
            ('B', 'B', 'B'): 3,
            ('G', 'G', 'G'): 2,
            ('O', 'O', 'O'): 2,
            ('L', 'L', 'L'): 1.5,
            ('C', 'C', 'C'): 1.2,
        }

    def spin(self, bet_amount):
        try:
            if self.user_manager.current_user['balance'] < bet_amount:
                return {"success": False, "message": "Недостаточно средств"}

            self.user_manager.update_balance(-bet_amount)
            result = [random.choice(self.symbols) for _ in range(3)]

            win_multiplier = 0
            if tuple(result) in self.payouts:
                win_multiplier = self.payouts[tuple(result)]

            win_amount = bet_amount * win_multiplier

            if win_amount > 0:
                self.user_manager.update_balance(win_amount)

            result_type = "win" if win_amount > 0 else "loss"
            self.user_manager.add_game_history(
                self.name, bet_amount, win_amount, result_type
            )

            return {
                "success": True,
                "result": result,  # Возвращаем символы для логики
                "win_amount": win_amount,
                "new_balance": self.user_manager.current_user['balance'],
                "is_near_win": self._check_near_win(result)
            }
        except Exception as e:
            return {"success": False, "message": f"Ошибка игры: {str(e)}"}

    def _check_near_win(self, result):
        unique_symbols = set(result)
        return len(unique_symbols) == 2

    def play(self, bet_amount):
        return self.spin(bet_amount)

    def get_game_widget(self):
        from games.slot_machine.slot_widget import SlotWidget
        return SlotWidget(self)