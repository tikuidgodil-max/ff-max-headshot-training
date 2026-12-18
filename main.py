import json
from pathlib import Path
from datetime import datetime
from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup

from storage import load_data, save_data, add_session, accuracy_percent

BG = (0.035, 0.035, 0.045, 1)
PANEL = (0.09, 0.065, 0.075, 1)
RED = (1, 0.12, 0.24, 1)
WHITE = (0.95, 0.94, 0.95, 1)
MUTED = (0.65, 0.62, 0.64, 1)

def label(text, size=16, color=WHITE, height=dp(34), bold=False):
    return Label(text=text, size_hint_y=None, height=height, color=color,
                 font_size=sp(size), bold=bold, halign="left", valign="middle")

def sp(value):
    return dp(value)

class GamingPanel(App):
    def build(self):
        self.data = load_data()
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        root.canvas.before.clear()
        with root.canvas.before:
            from kivy.graphics import Color, Rectangle
            Color(*BG)
            self.bg_rect = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=self._update_bg, size=self._update_bg)

        header = BoxLayout(size_hint_y=None, height=dp(62), orientation="vertical", spacing=dp(1))
        header.add_widget(label("CART3R  /  FF MAX", 22, RED, dp(34), True))
        header.add_widget(label("HEADSHOT TRAINING PANEL  •  v1.0", 10, MUTED, dp(22)))
        root.add_widget(header)

        self.body = BoxLayout(orientation="vertical", spacing=dp(8))
        root.add_widget(self.body)
        nav = GridLayout(cols=3, size_hint_y=None, height=dp(48), spacing=dp(6))
        for title, callback in [
            ("HOME", self.show_home), ("TRAIN", self.show_train), ("PROFILE", self.show_profile)
        ]:
            nav.add_widget(self.make_button(title, callback))
        root.add_widget(nav)
        self.show_home()
        return root

    def _update_bg(self, widget, value):
        self.bg_rect.pos = widget.pos
        self.bg_rect.size = widget.size

    def make_button(self, text, callback, height=44):
        b = Button(text=text, size_hint_y=None, height=dp(height),
                   background_normal="", background_down="",
                   background_color=RED, color=(1,1,1,1),
                   font_size=sp(13), bold=True)
        b.bind(on_release=lambda *_: callback())
        return b

    def clear_body(self):
        self.body.clear_widgets()

    def add_card(self, text, size=16, color=WHITE, height=dp(42), bold=False):
        card = BoxLayout(size_hint_y=None, height=height, padding=(dp(10), 0))
        from kivy.graphics import Color, RoundedRectangle
        with card.canvas.before:
            Color(*PANEL)
            card.bg = RoundedRectangle(pos=card.pos, size=card.size, radius=[dp(9)])
        card.bind(pos=lambda w, v: setattr(w.bg, "pos", w.pos),
                  size=lambda w, v: setattr(w.bg, "size", w.size))
        card.add_widget(label(text, size, color, height, bold))
        self.body.add_widget(card)

    def show_home(self):
        self.clear_body()
        name = self.data.get("nickname", "Player")
        sessions = self.data.get("sessions", [])
        total_shots = sum(x["shots"] for x in sessions)
        total_heads = sum(x["headshots"] for x in sessions)
        rate = accuracy_percent(total_heads, total_shots)
        self.add_card("WELCOME BACK, " + name.upper(), 18, RED, dp(48), True)
        self.add_card("TOTAL TRAINING SESSIONS     " + str(len(sessions)))
        self.add_card("TOTAL SHOTS                         " + str(total_shots))
        self.add_card("TOTAL HEADSHOTS               " + str(total_heads))
        self.add_card("HEADSHOT RATE                    " + str(rate) + "%", 18, RED, dp(48), True)
        self.add_card("TRAINING TIP", 15, RED, dp(38), True)
        self.add_card("Practice smooth tracking and controlled drag.", 13, MUTED, dp(54))
        self.body.add_widget(self.make_button("ADD TRAINING SESSION", self.show_train))

    def show_train(self):
        self.clear_body()
        self.add_card("TRAINING SESSION", 20, RED, dp(45), True)
        self.body.add_widget(label("Enter your practice results:", 13, MUTED))
        self.shots_input = TextInput(hint_text="Total shots (e.g. 100)", multiline=False,
                                     input_filter="int", size_hint_y=None, height=dp(46),
                                     background_color=PANEL, foreground_color=WHITE,
                                     hint_text_color=MUTED, cursor_color=RED)
        self.head_input = TextInput(hint_text="Headshots (e.g. 35)", multiline=False,
                                    input_filter="int", size_hint_y=None, height=dp(46),
                                    background_color=PANEL, foreground_color=WHITE,
                                    hint_text_color=MUTED, cursor_color=RED)
        self.note_input = TextInput(hint_text="Notes (optional)", multiline=False,
                                    size_hint_y=None, height=dp(46),
                                    background_color=PANEL, foreground_color=WHITE,
                                    hint_text_color=MUTED, cursor_color=RED)
        self.body.add_widget(self.shots_input)
        self.body.add_widget(self.head_input)
        self.body.add_widget(self.note_input)
        self.body.add_widget(self.make_button("SAVE SESSION", self.save_training))
        self.body.add_widget(self.make_button("VIEW TRAINING HISTORY", self.show_history))

    def save_training(self):
        try:
            shots = int(self.shots_input.text)
            heads = int(self.head_input.text)
            if shots <= 0 or heads < 0 or heads > shots:
                raise ValueError()
            add_session(self.data, shots, heads, self.note_input.text.strip())
            save_data(self.data)
            self.show_message("Saved", "Training session saved to player_data.json.")
            self.show_home()
        except (ValueError, TypeError):
            self.show_message("Check input", "Enter valid numbers. Headshots cannot exceed total shots.")

    def show_history(self):
        self.clear_body()
        self.add_card("TRAINING HISTORY", 20, RED, dp(45), True)
        sessions = list(reversed(self.data.get("sessions", [])))
        if not sessions:
            self.body.add_widget(label("No sessions saved yet.", 14, MUTED))
        for item in sessions[:30]:
            pct = accuracy_percent(item["headshots"], item["shots"])
            self.add_card(f'{item["date"]}  |  {item["headshots"]}/{item["shots"]}  |  {pct}%', 13)
            if item.get("note"):
                self.body.add_widget(label(item["note"], 11, MUTED, dp(28)))
        self.body.add_widget(self.make_button("BACK TO TRAINING", self.show_train))

    def show_profile(self):
        self.clear_body()
        self.add_card("PLAYER PROFILE", 20, RED, dp(45), True)
        self.body.add_widget(label("Player nickname", 13, MUTED))
        self.name_input = TextInput(text=self.data.get("nickname", ""),
                                    hint_text="Enter nickname", multiline=False,
                                    size_hint_y=None, height=dp(46),
                                    background_color=PANEL, foreground_color=WHITE,
                                    hint_text_color=MUTED, cursor_color=RED)
        self.body.add_widget(self.name_input)
        self.body.add_widget(self.make_button("SAVE PROFILE", self.save_profile))
        self.body.add_widget(self.make_button("RESET ALL TRAINING DATA", self.reset_data))

    def save_profile(self):
        name = self.name_input.text.strip()
        if not name:
            self.show_message("Nickname required", "Please enter a nickname.")
            return
        self.data["nickname"] = name[:24]
        save_data(self.data)
        self.show_message("Saved", "Player profile updated.")
        self.show_home()

    def reset_data(self):
        box = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        box.add_widget(label("Delete all training sessions and profile data?", 13))
        row = BoxLayout(size_hint_y=None, height=dp(44), spacing=dp(8))
        pop = Popup(title="Confirm reset", content=box, size_hint=(.88, .35))
        row.add_widget(self.make_button("CANCEL", pop.dismiss))
        def confirm():
            self.data = {"nickname": "Player", "sessions": []}
            save_data(self.data)
            pop.dismiss()
            self.show_home()
        row.add_widget(self.make_button("RESET", confirm))
        box.add_widget(row)
        pop.open()

    def show_message(self, title, message):
        content = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        content.add_widget(label(message, 13))
        pop = Popup(title=title, content=content, size_hint=(.86, .32))
        content.add_widget(self.make_button("OK", pop.dismiss))
        pop.open()

if __name__ == "__main__":
    GamingPanel().run()
