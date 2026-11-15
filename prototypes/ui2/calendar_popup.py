"""Calendario ttk: frecce giorno, PageUp/Down mese, Ctrl+Page anno, Invio conferma."""
import calendar
from datetime import date, timedelta
import tkinter as tk
from tkinter import ttk
from prototypes.ui2.periods import shift_month


class CalendarPopup(tk.Toplevel):
    def __init__(self, parent, selected, on_select):
        super().__init__(parent)
        self.title('Scegli data')
        self.transient(parent)
        self.selected = selected
        self.on_select = on_select
        self.header = ttk.Label(self)
        self.header.pack(pady=8)
        controls = ttk.Frame(self)
        controls.pack()
        for text, delta in (('« Anno', -12), ('‹ Mese', -1), ('Mese ›', 1), ('Anno »', 12)):
            ttk.Button(controls, text=text, command=lambda d=delta: self.move_month(d)).pack(side='left')
        self.grid_days = ttk.Frame(self, padding=8)
        self.grid_days.pack()
        ttk.Label(self, text='Frecce: giorno · Pag↑/↓: mese · Ctrl+Pag↑/↓: anno').pack()
        ttk.Button(self, text='Conferma', command=self.confirm).pack(pady=8)
        self.bind('<Escape>', lambda e: self.destroy())
        self.bind('<Return>', lambda e: self.confirm())
        for key, delta in (('Left', -1), ('Right', 1), ('Up', -7), ('Down', 7)):
            self.bind('<'+key+'>', lambda e, d=delta: self.move_day(d))
        self.bind('<Prior>', lambda e: self.move_month(-1))
        self.bind('<Next>', lambda e: self.move_month(1))
        self.bind('<Control-Prior>', lambda e: self.move_month(-12))
        self.bind('<Control-Next>', lambda e: self.move_month(12))
        self.render()
        self.grab_set()

    def move_month(self, delta):
        try:
            self.selected = shift_month(self.selected, delta)
        except (ValueError, OverflowError):
            return 'break'
        self.render()
        return 'break'

    def move_day(self, delta):
        try:
            self.selected += timedelta(days=delta)
        except OverflowError:
            return 'break'
        self.render()
        return 'break'

    def choose(self, day):
        self.selected = self.selected.replace(day=day)
        self.render()

    def render(self):
        for child in self.grid_days.winfo_children():
            child.destroy()
        self.header.configure(text=self.selected.strftime('%m/%Y') + ' · ' + self.selected.strftime('%d/%m/%Y'))
        for col, label in enumerate(('Lun', 'Mar', 'Mer', 'Gio', 'Ven', 'Sab', 'Dom')):
            ttk.Label(self.grid_days, text=label).grid(row=0, column=col)
        for row, week in enumerate(calendar.monthcalendar(self.selected.year, self.selected.month), 1):
            for col, day in enumerate(week):
                if day:
                    button = ttk.Button(self.grid_days, text=str(day), width=4,
                        command=lambda d=day: self.choose(d))
                    button.grid(row=row, column=col)
                    if day == self.selected.day:
                        button.state(['pressed'])
                        button.focus_set()

    def confirm(self):
        self.on_select(self.selected)
        self.destroy()
