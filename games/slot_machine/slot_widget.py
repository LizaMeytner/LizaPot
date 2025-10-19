from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.widget import Widget
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.properties import ListProperty, StringProperty, NumericProperty, BooleanProperty
from kivy.graphics import Color, Rectangle, Line
import random
import os


class SlotReel(BoxLayout):
    """Барабан с эффектом бегущей ленты"""
    symbol_files = {
        'C': 'assets/images/cherry.png',
        'L': 'assets/images/lemon.png',
        'O': 'assets/images/orange.png',
        'G': 'assets/images/grape.png',
        'B': 'assets/images/bell.png',
        'D': 'assets/images/diamond.png',
        '7': 'assets/images/seven.png'
    }
    is_spinning = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.size_hint = (1, 1)
        self.spin_event = None
        self.scroll_pos = 0
        self.symbol_height = 80
        self.symbols_in_strip = 12  # Больше символов для плавности
        self.current_strip_symbols = []
        self.final_symbol = None

        # Очищаем canvas
        self.canvas.before.clear()

        # Фон барабана с ОБРЕЗКОЙ через stencil
        with self.canvas.before:
            Color(0.2, 0.2, 0.4, 1)
            self.bg_rect = Rectangle(size=self.size, pos=self.pos)

        self.bind(size=self._update_rect, pos=self._update_rect)

        # Контейнер для символов с ОГРАНИЧЕНИЕМ РАЗМЕРА
        from kivy.uix.image import Image
        self.symbol_images = []
        self.generate_random_strip()

    def _update_rect(self, instance, value):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size
        self.update_symbol_positions()

    def generate_random_strip(self, final_symbol=None):
        """Генерируем случайную ленту символов"""
        from kivy.uix.image import Image

        # Очищаем старые символы
        for img in self.symbol_images:
            self.remove_widget(img)
        self.symbol_images = []

        # Генерируем случайную последовательность
        all_symbols = list(self.symbol_files.keys())
        self.current_strip_symbols = []

        for i in range(self.symbols_in_strip):
            symbol = random.choice(all_symbols)
            self.current_strip_symbols.append(symbol)

            img = Image(
                source=self.symbol_files[symbol],
                size_hint=(1, None),
                height=self.symbol_height,
                allow_stretch=True,
                keep_ratio=False
            )
            self.symbol_images.append(img)
            self.add_widget(img)

    def update_symbol_positions(self):
        """Обновляем позиции символов при скролле - ТОЛЬКО ВНИЗ"""
        total_height = self.symbol_height * self.symbols_in_strip

        for i, img in enumerate(self.symbol_images):
            # ВСЕГДА двигаем ВНИЗ (положительное значение)
            y_pos = (self.scroll_pos + i * self.symbol_height) % total_height
            # Ограничиваем позицию внутри барабана
            img.y = self.y + (self.height - self.symbol_height) / 2 - y_pos
            img.x = self.x
            img.width = self.width

    def start_spin(self):
        """Запускаем вращение барабана"""
        self.is_spinning = True
        # Случайная начальная скорость ТОЛЬКО ВНИЗ
        self.scroll_speed = random.randint(20, 30)
        self.start_time = Clock.get_time()
        self.spin_event = Clock.schedule_interval(self.update_spin, 1 / 60)

    def update_spin(self, dt):
        """Обновляем анимацию вращения - ТОЛЬКО ВНИЗ"""
        if self.is_spinning:
            elapsed = Clock.get_time() - self.start_time

            # Простое линейное замедление без смены направления
            if elapsed > 1.0:
                slowdown = max(0.1, 2.0 - elapsed)  # Замедление после 1 секунды
                self.scroll_speed = max(2, self.scroll_speed * slowdown)

            # ВСЕГДА двигаем ВНИЗ
            self.scroll_pos += self.scroll_speed
            self.update_symbol_positions()

    def stop_spin(self, final_symbol):
        """Останавливаем барабан на заданном символе"""
        self.final_symbol = final_symbol
        self.is_spinning = False

        if self.spin_event:
            self.spin_event.cancel()

        # ПРОСТАЯ остановка - находим ближайшую позицию и плавно к ней
        self.align_to_final_symbol()

    def align_to_final_symbol(self):
        """Выравниваем на финальный символ БЕЗ СМЕНЫ НАПРАВЛЕНИЯ"""
        # Находим позицию где есть нужный символ
        possible_positions = []
        for i, symbol in enumerate(self.current_strip_symbols):
            if symbol == self.final_symbol:
                possible_positions.append(i)

        if possible_positions:
            # Берем случайную подходящую позицию
            target_index = random.choice(possible_positions)

            # Вычисляем целевую позицию скролла (продолжаем движение ВНИЗ)
            current_pos = self.scroll_pos % (self.symbol_height * self.symbols_in_strip)
            target_scroll = target_index * self.symbol_height

            # Вычисляем кратчайший путь ВНИЗ
            if target_scroll < current_pos:
                target_scroll += self.symbol_height * self.symbols_in_strip

            # Плавная анимация к целевой позиции
            distance = target_scroll - current_pos
            duration = distance / 100.0  # Скорость замедления

            anim = Animation(
                scroll_pos=target_scroll,
                duration=min(1.0, max(0.3, duration)),  # Ограничиваем длительность
                transition='out_cubic'
            )
            anim.start(self)


class SlotWidget(BoxLayout):
    balance = NumericProperty(0)
    is_spinning = BooleanProperty(False)

    def __init__(self, slot_game, **kwargs):
        super().__init__(**kwargs)
        self.slot_game = slot_game
        self.orientation = 'vertical'
        self.spinning_time = 2
        self.reels = []

        # Очищаем перед созданием
        self.clear_widgets()
        self.canvas.before.clear()

        # Фон
        with self.canvas.before:
            Color(0.15, 0.1, 0.2, 1)
            self.rect = Rectangle(size=self.size, pos=self.pos)

        self.bind(size=self._update_rect, pos=self._update_rect)
        self.create_ui()

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def create_ui(self):
        """Создаем полностью новый интерфейс"""
        # Очищаем все старые виджеты
        self.clear_widgets()

        # Заголовок
        title_label = Label(
            text='🎰 SLOT MACHINE 🎰',
            font_size='24sp',
            size_hint_y=0.1,
            color=(1, 0.9, 0.3, 1),
            bold=True
        )
        self.add_widget(title_label)

        # Индикатор выигрышной линии
        line_indicator = BoxLayout(
            size_hint_y=0.05,
            padding=(30, 5)
        )

        with line_indicator.canvas:
            Color(1, 0.9, 0.3, 0.7)
            Line(
                points=[line_indicator.x, line_indicator.y + line_indicator.height / 2,
                        line_indicator.right, line_indicator.y + line_indicator.height / 2],
                width=3
            )

        line_label = Label(
            text='← ВЫИГРЫШНАЯ ЛИНИЯ →',
            font_size='12sp',
            color=(1, 0.9, 0.3, 1)
        )
        line_indicator.add_widget(line_label)
        self.add_widget(line_indicator)

        # Панель барабанов
        reels_container = BoxLayout(
            orientation='horizontal',
            size_hint_y=0.4,
            padding=20,
            spacing=10
        )

        # Добавляем обрезку через canvas
        with reels_container.canvas.before:
            Color(0.1, 0.08, 0.15, 0.9)
            self.reels_bg = Rectangle(size=reels_container.size, pos=reels_container.pos)
            reels_container.bind(
                size=lambda inst, val: setattr(self.reels_bg, 'size', val),
                pos=lambda inst, val: setattr(self.reels_bg, 'pos', val)
            )

        # Создаем 3 новых барабана
        self.reels = []
        for i in range(3):
            reel = SlotReel()
            self.reels.append(reel)
            reels_container.add_widget(reel)

        self.add_widget(reels_container)

        # Легенда символов
        legend_layout = BoxLayout(
            size_hint_y=0.08,
            spacing=5,
            padding=(10, 0)
        )

        symbols_info = [
            ('C', '🍒 Вишня'), ('L', '🍋 Лимон'), ('O', '🍊 Апельсин'),
            ('G', '🍇 Виноград'), ('B', '🔔 Колокол'), ('D', '💎 Алмаз'), ('7', '7 Семерка')
        ]

        for symbol, name in symbols_info:
            legend_item = Label(
                text=name,
                font_size='10sp',
                color=(0.8, 0.8, 1, 1)
            )
            legend_layout.add_widget(legend_item)

        self.add_widget(legend_layout)

        # Кнопки ставок
        bets_layout = BoxLayout(
            size_hint_y=0.15,
            spacing=10,
            padding=10
        )

        bet_amounts = [10, 50, 100]
        for bet in bet_amounts:
            btn = Button(
                text=f'🎯 Ставка: {bet}',
                font_size='16sp',
                background_color=(0.2, 0.6, 0.8, 1),
                background_normal='',
                color=(1, 1, 1, 1)
            )
            btn.bind(on_press=lambda instance, b=bet: self.spin(b))
            bets_layout.add_widget(btn)

        self.add_widget(bets_layout)

        # Информационная панель
        info_layout = BoxLayout(
            size_hint_y=0.12,
            spacing=10,
            padding=10
        )

        self.balance_label = Label(
            text=f'💰 Баланс: {self.balance}',
            font_size='18sp',
            color=(1, 1, 1, 1)
        )

        self.result_label = Label(
            text='🎲 Нажмите кнопку для игры!',
            font_size='16sp',
            color=(1, 1, 1, 1)
        )

        info_layout.add_widget(self.balance_label)
        info_layout.add_widget(self.result_label)

        self.add_widget(info_layout)

        # Кнопка назад
        back_btn = Button(
            text='← Назад в лобби',
            font_size='14sp',
            size_hint_y=0.08,
            background_color=(0.8, 0.2, 0.2, 1),
            background_normal='',
            color=(1, 1, 1, 1)
        )
        back_btn.bind(on_press=self.go_back)
        self.add_widget(back_btn)

        # Обновляем баланс после создания UI
        self.update_balance()

    def update_balance(self):
        if self.slot_game.user_manager.current_user:
            self.balance = self.slot_game.user_manager.current_user['balance']
            if hasattr(self, 'balance_label'):
                self.balance_label.text = f'💰 Баланс: {self.balance}'

    def spin(self, bet_amount):
        if self.is_spinning:
            return

        if self.balance < bet_amount:
            self.result_label.text = "❌ Недостаточно средств!"
            self.result_label.color = (1, 0, 0, 1)
            return

        self.is_spinning = True
        self.result_label.text = "🎰 Барабаны крутятся..."
        self.result_label.color = (1, 1, 1, 1)

        # Получаем результат ДО начала вращения
        result = self.slot_game.spin(bet_amount)

        if result["success"]:
            # Запускаем барабаны со случайной задержкой для несинхронности
            for i, reel in enumerate(self.reels):
                delay = random.uniform(0, 0.3)  # Случайная задержка до 0.3 секунд
                Clock.schedule_once(
                    lambda dt, r=reel, s=result["result"][i]: r.start_spin(),
                    delay
                )

            # Останавливаем барабаны в разное время
            Clock.schedule_once(lambda dt: self.stop_reel(0, result["result"][0]), 1.5 + random.uniform(0, 0.2))
            Clock.schedule_once(lambda dt: self.stop_reel(1, result["result"][1]), 2.0 + random.uniform(0, 0.2))
            Clock.schedule_once(lambda dt: self.stop_reel(2, result["result"][2]), 2.5 + random.uniform(0, 0.2))

            Clock.schedule_once(lambda dt: self.finish_spin(result), 3.0)
        else:
            self.result_label.text = result["message"]
            self.result_label.color = (1, 0, 0, 1)
            self.is_spinning = False

    def stop_reel(self, reel_index, symbol):
        """Останавливаем конкретный барабан"""
        if reel_index < len(self.reels):
            self.reels[reel_index].stop_spin(symbol)

    def finish_spin(self, result):
        """Завершаем спин и показываем результат"""
        print("DEBUG: finish_spin called")  # Отладка
        self.update_balance()

        if result["win_amount"] > 0:
            self.result_label.text = f'🎉 ПОБЕДА! +{result["win_amount"]}'
            self.result_label.color = (0, 1, 0, 1)
            print("DEBUG: Win animation would start here")  # Отладка
        else:
            self.result_label.text = '😢 Повезет в следующий раз!'
            self.result_label.color = (1, 1, 1, 1)
            print("DEBUG: Loss message shown")  # Отладка

        self.is_spinning = False
        print("DEBUG: finish_spin completed")  # Отладка

    def go_back(self, instance):
        from kivy.app import App
        App.get_running_app().root.current = 'lobby'