import json
import os
from datetime import datetime

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, RoundedRectangle
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.utils import get_color_from_hex
from kivy.uix.scrollview import ScrollView

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
except Exception:
    arabic_reshaper = None
    get_display = None

# Pistachio palette from the original desktop version
BG = '#EEF6EF'
WHITE = '#F5FAF5'
PISTACHIO = '#DDF58E'
PISTACHIO_DARK = '#91B83D'
TEXT = '#101810'
MUTED = '#526B55'
DANGER = '#E05A5A'
CARD = '#F9FCF8'


def fa(text):
    """Shape Persian/Arabic text for display when optional libraries are present."""
    if arabic_reshaper and get_display:
        try:
            return get_display(arabic_reshaper.reshape(str(text)))
        except Exception:
            pass
    return str(text)


def rgba(hex_color):
    return get_color_from_hex(hex_color)


class RoundedBox(BoxLayout):
    def __init__(self, color=CARD, radius=18, **kwargs):
        super().__init__(**kwargs)
        self._color = color
        self._radius = dp(radius)
        with self.canvas.before:
            self._bg_color = Color(*rgba(color))
            self._bg_rect = RoundedRectangle(pos=self.pos, size=self.size, radius=[self._radius])
        self.bind(pos=self._update_bg, size=self._update_bg)

    def _update_bg(self, *_):
        self._bg_rect.pos = self.pos
        self._bg_rect.size = self.size


class TaskRow(RoundedBox):
    def __init__(self, app, index, task, **kwargs):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(68),
                         padding=[dp(10), dp(7)], spacing=dp(8), color=CARD, **kwargs)
        self.app = app
        self.task = task
        self.index = index
        done = task.get('done', False)

        self.check_btn = Button(text='✓' if done else '○', size_hint_x=None, width=dp(44),
                                background_normal='', background_color=rgba(PISTACHIO if done else BG),
                                color=rgba(TEXT), font_size='22sp')
        self.check_btn.bind(on_release=lambda *_: self.app.toggle_task(self.task['id']))
        self.add_widget(self.check_btn)

        title = Label(text=fa(task.get('text', '')), color=rgba(MUTED if done else TEXT),
                      font_size='16sp', halign='right', valign='middle', shorten=True,
                      text_size=(0, None), size_hint_x=1)
        title.bind(size=lambda inst, val: setattr(inst, 'text_size', (val[0], None)))
        self.add_widget(title)

        delete_btn = Button(text='×', size_hint_x=None, width=dp(42),
                            background_normal='', background_color=rgba('#FBE8E8'),
                            color=rgba(DANGER), font_size='25sp')
        delete_btn.bind(on_release=lambda *_: self.app.confirm_delete(self.task['id']))
        self.add_widget(delete_btn)


class ToDoMRApp(App):
    title = 'To-Do List MR'

    def build(self):
        Window.clearcolor = rgba(BG)
        self.tasks = []
        self.load_tasks()

        root = BoxLayout(orientation='vertical', padding=[dp(16), dp(16), dp(16), dp(10)], spacing=dp(12))

        header = RoundedBox(orientation='vertical', size_hint_y=None, height=dp(132),
                            padding=[dp(18), dp(14)], spacing=dp(5), color=WHITE)
        header.add_widget(Label(text='To-Do List  ✓', color=rgba(TEXT), font_size='27sp',
                                bold=True, halign='right', valign='middle'))
        header.add_widget(Label(text=fa('مدیریت حرفه‌ای کارهای روزانه'), color=rgba(PISTACHIO_DARK),
                                font_size='16sp', bold=True, halign='right', valign='middle'))
        self.clock_label = Label(text='', color=rgba(MUTED), font_size='12sp', halign='right')
        header.add_widget(self.clock_label)
        root.add_widget(header)

        entry_card = RoundedBox(orientation='horizontal', size_hint_y=None, height=dp(62),
                                padding=dp(7), spacing=dp(8), color=WHITE)
        self.task_input = TextInput(hint_text=fa('کار جدید خود را اینجا بنویسید...'),
                                    multiline=False, halign='right', font_size='16sp',
                                    foreground_color=rgba(TEXT), hint_text_color=rgba(MUTED),
                                    background_normal='', background_active='',
                                    background_color=rgba('#F5FBEF'), padding=[dp(10), dp(13)])
        self.task_input.bind(on_text_validate=lambda *_: self.add_task())
        entry_card.add_widget(self.task_input)
        add_btn = Button(text=fa('افزودن +'), size_hint_x=None, width=dp(100),
                         background_normal='', background_color=rgba(PISTACHIO),
                         color=rgba(TEXT), bold=True, font_size='15sp')
        add_btn.bind(on_release=lambda *_: self.add_task())
        entry_card.add_widget(add_btn)
        root.add_widget(entry_card)

        stats = RoundedBox(orientation='vertical', size_hint_y=None, height=dp(82),
                           padding=[dp(12), dp(8)], spacing=dp(6), color=WHITE)
        self.stats_label = Label(text='', color=rgba(TEXT), font_size='13sp', halign='right')
        stats.add_widget(self.stats_label)
        self.progress = ProgressBar(max=100, value=0, size_hint_y=None, height=dp(13))
        stats.add_widget(self.progress)
        root.add_widget(stats)

        list_header = BoxLayout(orientation='horizontal', size_hint_y=None, height=dp(38))
        list_header.add_widget(Label(text=fa('📋  لیست کارها'), color=rgba(TEXT), bold=True,
                                     font_size='17sp', halign='right'))
        clear_btn = Button(text=fa('حذف انجام‌شده‌ها'), size_hint_x=None, width=dp(145),
                           background_normal='', background_color=rgba(BG),
                           color=rgba(DANGER), font_size='12sp')
        clear_btn.bind(on_release=lambda *_: self.clear_done())
        list_header.add_widget(clear_btn)
        root.add_widget(list_header)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        self.rows_box = BoxLayout(orientation='vertical', size_hint_y=None, spacing=dp(8),
                                  padding=[0, dp(2), 0, dp(8)])
        self.rows_box.bind(minimum_height=self.rows_box.setter('height'))
        self.scroll.add_widget(self.rows_box)
        root.add_widget(self.scroll)

        self.refresh_tasks()
        Clock.schedule_interval(self.update_clock, 30)
        self.update_clock()
        return root

    def update_clock(self, *_):
        self.clock_label.text = datetime.now().strftime('%H:%M  |  %Y/%m/%d')

    def data_path(self):
        return os.path.join(self.user_data_dir, 'tasks.json')

    def load_tasks(self):
        try:
            with open(self.data_path(), 'r', encoding='utf-8') as f:
                self.tasks = json.load(f)
        except (OSError, ValueError, TypeError):
            self.tasks = []

    def save_tasks(self):
        os.makedirs(self.user_data_dir, exist_ok=True)
        with open(self.data_path(), 'w', encoding='utf-8') as f:
            json.dump(self.tasks, f, ensure_ascii=False, indent=2)

    def add_task(self):
        value = self.task_input.text.strip()
        if not value:
            self.show_message('لطفاً متن کار را وارد کنید.')
            return
        self.tasks.append({'id': int(datetime.now().timestamp() * 1000000), 'text': value, 'done': False})
        self.task_input.text = ''
        self.save_tasks()
        self.refresh_tasks()

    def toggle_task(self, task_id):
        for task in self.tasks:
            if task['id'] == task_id:
                task['done'] = not task.get('done', False)
                break
        self.save_tasks()
        self.refresh_tasks()

    def confirm_delete(self, task_id):
        task = next((t for t in self.tasks if t['id'] == task_id), None)
        if not task:
            return
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(12))
        content.add_widget(Label(text=fa('این کار حذف شود؟'), color=rgba(TEXT), font_size='16sp'))
        actions = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        popup = Popup(title=fa('تأیید حذف'), content=content, size_hint=(.82, .30),
                      separator_color=rgba(PISTACHIO_DARK))
        yes = Button(text=fa('حذف'), background_normal='', background_color=rgba('#FBE8E8'), color=rgba(DANGER))
        no = Button(text=fa('انصراف'), background_normal='', background_color=rgba(PISTACHIO), color=rgba(TEXT))
        yes.bind(on_release=lambda *_: (self.delete_task(task_id), popup.dismiss()))
        no.bind(on_release=popup.dismiss)
        actions.add_widget(yes)
        actions.add_widget(no)
        content.add_widget(actions)
        popup.open()

    def delete_task(self, task_id):
        self.tasks = [t for t in self.tasks if t['id'] != task_id]
        self.save_tasks()
        self.refresh_tasks()

    def clear_done(self):
        count = sum(1 for t in self.tasks if t.get('done'))
        if not count:
            self.show_message('هیچ کار انجام‌شده‌ای وجود ندارد.')
            return
        content = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(12))
        content.add_widget(Label(text=fa(f'{count} کار انجام‌شده حذف شود؟'), color=rgba(TEXT)))
        actions = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        popup = Popup(title=fa('پاکسازی'), content=content, size_hint=(.85, .30))
        yes = Button(text=fa('بله، حذف کن'), background_normal='', background_color=rgba('#FBE8E8'), color=rgba(DANGER))
        no = Button(text=fa('انصراف'), background_normal='', background_color=rgba(PISTACHIO), color=rgba(TEXT))
        yes.bind(on_release=lambda *_: (self.remove_done(), popup.dismiss()))
        no.bind(on_release=popup.dismiss)
        actions.add_widget(yes)
        actions.add_widget(no)
        content.add_widget(actions)
        popup.open()

    def remove_done(self):
        self.tasks = [t for t in self.tasks if not t.get('done')]
        self.save_tasks()
        self.refresh_tasks()

    def show_message(self, message):
        label = Label(text=fa(message), color=rgba(TEXT), font_size='15sp')
        Popup(title=fa('اطلاع'), content=label, size_hint=(.82, .24),
              separator_color=rgba(PISTACHIO_DARK)).open()

    def refresh_tasks(self):
        if not hasattr(self, 'rows_box'):
            return
        self.rows_box.clear_widgets()
        total = len(self.tasks)
        done = sum(1 for t in self.tasks if t.get('done'))
        remaining = total - done
        percent = int(done / total * 100) if total else 0
        self.stats_label.text = fa(f'کل: {total}     انجام‌شده: {done}     باقی‌مانده: {remaining}     {percent}%')
        self.progress.value = percent
        if not self.tasks:
            self.rows_box.add_widget(Widget(size_hint_y=None, height=dp(35)))
            self.rows_box.add_widget(Label(text=fa('✨ لیست شما خالی است'), color=rgba(TEXT),
                                           font_size='18sp', size_hint_y=None, height=dp(55)))
            self.rows_box.add_widget(Label(text=fa('اولین کار خود را اضافه کنید و شروع کنید'),
                                           color=rgba(MUTED), font_size='13sp',
                                           size_hint_y=None, height=dp(35)))
        else:
            for i, task in enumerate(self.tasks, 1):
                self.rows_box.add_widget(TaskRow(self, i, task))


if __name__ == '__main__':
    ToDoMRApp().run()
