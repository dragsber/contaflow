"""UI-2 avviabile: sv-ttk, archivio sintetico o copia scelta e confermata."""
from datetime import date
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from prototypes.ui.run import UI1
from prototypes.ui.presentation import money
from prototypes.ui2.data import synthetic, load
from prototypes.ui2.history import aggregate
from prototypes.ui2.periods import PRESETS, bounds, parse_day, plot_width
from prototypes.ui2.calendar_popup import CalendarPopup


class UI2(UI1):
    def __init__(self, snapshot):
        self.ready = False
        super().__init__(snapshot, 'sv-ttk', reference_date=max(
            (date.fromisoformat(r['occurred_at'][:10]) for r in snapshot.movements), default=date.today()))
        self.title('ContaFlow UI-2.1 · consultazione · DATI SINTETICI')
        self.chart_page = ttk.Frame(self.container)
        self.chart_page.columnconfigure(0, weight=1)
        self.chart_page.rowconfigure(4, weight=1)
        self.currency = tk.StringVar()
        self.granularity = tk.StringVar(value='Mesi')
        self.start = tk.StringVar()
        self.end = tk.StringVar()
        self.mode = tk.StringVar(value='Raggruppate')
        self.direction = tk.StringVar(value='Uscite')
        self.preset = 'Ultimi 3 mesi'
        self.period_note = ''
        self.category_context = None
        self.last_account = 'Tutti i conti'
        self.updating = False
        self.colors = {}
        self.series_vars = {}
        controls = ttk.Frame(self.chart_page)
        controls.grid(row=0, column=0, sticky='ew')
        for label, var, values in (
            ('Conto', self.account_var, self.account_names),
            ('Valuta', self.currency, ('', 'EUR', 'CHF')),
            ('Mostra', self.direction, ('Uscite', 'Entrate', 'Entrambe')),
        ):
            ttk.Label(controls, text=label).pack(side='left', padx=4)
            ttk.Combobox(controls, textvariable=var, values=values, state='readonly', width=17).pack(side='left')
        period_area = ttk.Frame(self.chart_page)
        period_area.grid(row=1, column=0, sticky='ew')
        quick = ttk.Frame(period_area)
        quick.pack(fill='x', pady=6)
        self.preset_buttons = {}
        for index, label in enumerate(PRESETS):
            button = ttk.Button(quick, text=label, command=lambda l=label: self.choose_period(l))
            button.grid(row=index//3, column=index%3, sticky='ew', padx=2, pady=2)
            quick.columnconfigure(index%3, weight=1)
            self.preset_buttons[label] = button
        ttk.Button(period_area, text='Filtri avanzati / date', command=self.toggle_advanced).pack(anchor='w')
        self.advanced = ttk.Frame(period_area)
        for index, (label, var) in enumerate((('Dal', self.start), ('Al', self.end))):
            ttk.Label(self.advanced, text=label).grid(row=0, column=index*3)
            ttk.Entry(self.advanced, textvariable=var, width=12).grid(row=0, column=index*3+1)
            ttk.Button(self.advanced, text='Calendario', command=lambda v=var: self.calendar(v)).grid(row=0, column=index*3+2)
        for index, (var, values) in enumerate(((self.granularity, ('Mesi', 'Settimane ISO')), (self.mode, ('Raggruppate', 'Impilate')))):
            ttk.Combobox(self.advanced, textvariable=var, values=values, state='readonly', width=18).grid(row=1, column=index*3, columnspan=3, pady=5)
        ttk.Button(self.advanced, text='Consulta copia…', command=self.open_copy).grid(row=2, column=0, columnspan=3)
        legend_shell = ttk.Frame(self.chart_page)
        legend_shell.grid(row=2, column=0, sticky='ew')
        self.legend_canvas = tk.Canvas(legend_shell, height=42)
        self.legend_canvas.pack(fill='x')
        self.legend = ttk.Frame(self.legend_canvas)
        self.legend_canvas.create_window(0, 0, anchor='nw', window=self.legend)
        bar = ttk.Scrollbar(legend_shell, orient='horizontal', command=self.legend_canvas.xview)
        bar.pack(fill='x')
        self.legend_canvas.configure(xscrollcommand=bar.set)
        legend_actions = ttk.Frame(legend_shell)
        legend_actions.pack(fill='x')
        ttk.Button(legend_actions, text='Seleziona tutte', command=lambda: self.select_categories(True)).pack(side='left')
        ttk.Button(legend_actions, text='Deseleziona tutte', command=lambda: self.select_categories(False)).pack(side='left')
        self.info = ttk.Label(self.chart_page, wraplength=650)
        self.info.grid(row=3, column=0, sticky='ew')
        self.canvas = tk.Canvas(self.chart_page, background='white')
        self.canvas.grid(row=4, column=0, sticky='nsew')
        scroll = ttk.Scrollbar(self.chart_page, orient='horizontal', command=self.canvas.xview)
        scroll.grid(row=5, column=0, sticky='ew')
        self.canvas.configure(xscrollcommand=scroll.set)
        self.hover = ttk.Label(self.chart_page, text='Passa su una colonna per categoria, periodo e importo.')
        self.hover.grid(row=6, column=0, sticky='w')
        self.canvas.bind('<Configure>', lambda e: self.draw())
        self._legend()
        for var in (self.account_var, self.currency, self.granularity, self.mode, self.direction):
            var.trace_add('write', lambda *_: self.draw())
        for var in (self.start, self.end):
            var.trace_add('write', self.date_edited)
        self.ready = True
        self.choose_period('Ultimi 3 mesi')

    def date_edited(self, *_):
        if self.updating or not self.ready:
            return
        self.preset = 'Personalizzato'
        self.period_note = ''
        self.highlight_period()
        self.draw()

    def toggle_advanced(self):
        if self.advanced.winfo_manager():
            self.advanced.pack_forget()
        else:
            self.advanced.pack(fill='x', pady=6)

    def calendar(self, var):
        try:
            selected = parse_day(var.get())
        except ValueError:
            selected = date.today()
        def selected_day(day):
            self.preset = 'Personalizzato'
            var.set(day.strftime('%d/%m/%Y'))
            self.highlight_period()
        CalendarPopup(self, selected, selected_day)

    def highlight_period(self):
        for label, button in self.preset_buttons.items():
            button.state(['pressed'] if label == self.preset else ['!pressed'])

    def choose_period(self, label):
        self.preset = label
        self.highlight_period()
        if label == 'Personalizzato':
            if not self.advanced.winfo_manager():
                self.advanced.pack(fill='x', pady=6)
            return
        account = self.account_var.get()
        days = [date.fromisoformat(r['occurred_at'][:10]) for r in self.snapshot.movements
                if (account == 'Tutti i conti' or r['account'] == account)
                and (not self.currency.get() or r['currency'] == self.currency.get())]
        first, last, fallback = bounds(label, date.today(), days)
        self.period_note = 'Nessun movimento nel periodo rapido: mostrato storico disponibile. ' if fallback else ''
        self.updating = True
        self.start.set(first.strftime('%d/%m/%Y') if first else '')
        self.end.set(last.strftime('%d/%m/%Y') if last else '')
        self.updating = False
        self.draw()

    def select_categories(self, value):
        for var in self.series_vars.values():
            var.set(value)
        self.draw()

    def _legend(self):
        previous = {c: v.get() for c, v in self.series_vars.items()}
        for child in self.legend.winfo_children():
            child.destroy()
        self.series_vars = {}
        account = self.account_var.get()
        currency = self.currency.get()
        allowed = {'uscita'} if self.direction.get() == 'Uscite' else {'entrata'} if self.direction.get() == 'Entrate' else {'uscita', 'entrata'}
        names = sorted({r['category'] for r in self.snapshot.movements if r['category']
                        and r.get('category_type') in allowed and r['currency'] == currency
                        and (account == 'Tutti i conti' or r['account'] == account)})
        import colorsys
        for category in names:
            if category not in self.colors:
                rgb = colorsys.hsv_to_rgb((len(self.colors)*0.61803398875)%1, .65, .65)
                self.colors[category] = '#'+''.join(f'{int(v*255):02x}' for v in rgb)
            var = tk.BooleanVar(value=previous.get(category, True))
            self.series_vars[category] = var
            banner = ttk.Frame(self.legend, padding=4)
            banner.pack(side='left')
            tk.Label(banner, background=self.colors[category], width=2).pack(side='left')
            ttk.Checkbutton(banner, text=category, variable=var, command=self.draw).pack(side='left')
        self.legend.update_idletasks()
        self.legend_canvas.configure(scrollregion=self.legend_canvas.bbox('all'))

    def show_screen(self, route, title=''):
        if route == 'placeholder' and title == 'Budget e report' and self.ready:
            self.overview.grid_remove()
            self.register.grid_remove()
            self.chart_page.grid(row=0, column=0, sticky='nsew')
            self.active = 'chart'
            self.draw()
        else:
            if self.ready:
                self.chart_page.grid_remove()
            super().show_screen(route, title)

    def refresh(self):
        super().refresh()
        if self.ready:
            self.draw()

    def all_history(self):
        self.choose_period('Tutto lo storico')

    def open_copy(self):
        path = filedialog.askopenfilename(parent=self, title='Scegli una COPIA del database')
        if not path or not messagebox.askyesno('Conferma consultazione',
                'Confermi che è una copia scelta da te? Verrà letta senza migrazioni e senza scritture.', parent=self):
            return
        try:
            snapshot = load(path)
        except (sqlite3.Error, ValueError, OSError, KeyError):
            messagebox.showerror('Archivio non disponibile', 'Copia illeggibile o schema incompatibile. Nessuna migrazione eseguita.', parent=self)
            return
        self.snapshot = snapshot
        self.account_names = ['Tutti i conti'] + [r['name'] for r in snapshot.accounts]
        def update_boxes(widget):
            for child in widget.winfo_children():
                if isinstance(child, ttk.Combobox) and str(child.cget('textvariable')) == str(self.account_var):
                    child.configure(values=self.account_names)
                update_boxes(child)
        update_boxes(self)
        self._legend()
        self.title('ContaFlow UI-2 · COPIA IN CONSULTAZIONE')
        self.reset_filters()
        self.currency.set('')
        self.all_history()
        self.refresh()

    def draw(self):
        if not self.ready or self.updating:
            return
        self.canvas.delete('all')
        account = None if self.account_var.get() == 'Tutti i conti' else self.account_var.get()
        if self.last_account != self.account_var.get():
            self.last_account = self.account_var.get()
            if account is None:
                self.currency.set('')
                return
        currency = next((a['currency'] for a in self.snapshot.accounts if a['name'] == account), self.currency.get())
        if account and self.currency.get() != currency:
            self.currency.set(currency)
            return
        context = (account, currency, self.direction.get())
        if context != self.category_context:
            self.category_context = context
            self._legend()
            if self.preset != 'Personalizzato':
                self.choose_period(self.preset)
                return
        try:
            start = parse_day(self.start.get()).isoformat() if self.start.get() else ''
            end = parse_day(self.end.get()).isoformat() if self.end.get() else ''
            labels, series, fees = aggregate(self.snapshot.movements, currency=currency, account=account,
                start=start, end=end, weekly=self.granularity.get() == 'Settimane ISO',
                categories={c for c, v in self.series_vars.items() if v.get()})
        except ValueError as error:
            self.info.configure(text=str(error))
            return
        totals = (f'{len(series)} categorie · Totale selezionato: {money(sum(sum(v.values()) for v in series.values()), currency)}'
                  if series else 'Nessuna serie / nessun dato')
        self.info.configure(text=f'Andamento economico · {self.period_note}{self.start.get() or "inizio storico"} — {self.end.get() or "fine storico"} · {currency} · Importi firmati, come Consuntivo sottovoci. Commissioni separate: {money(fees, currency)}\n{totals or "Nessuna serie / nessun dato"}')
        width, height = max(self.canvas.winfo_width(), 600), max(self.canvas.winfo_height(), 200)
        width = plot_width(width, len(labels))
        self.canvas.configure(scrollregion=(0, 0, width, height))
        if not labels or not series:
            return
        if self.mode.get() == 'Impilate':
            positive = max(sum(max(v[label], 0) for v in series.values()) for label in labels)
            negative = min(sum(min(v[label], 0) for v in series.values()) for label in labels)
        else:
            positive = max([v for values in series.values() for v in values.values()] + [0])
            negative = min([v for values in series.values() for v in values.values()] + [0])
        if positive == negative:
            positive = 1
        scale = (height - 65) / float(positive - negative)
        zero = 20 + float(positive) * scale
        margin = max(110, len(money(max(abs(positive), abs(negative)), currency))*8+15)
        self.canvas.create_line(margin, zero, width, zero, fill='#555555')
        for tick in range(5):
            value = negative + (positive-negative)*tick/4
            self.canvas.create_text(margin-10, 20 + float(positive-value)*scale, text=money(value, currency), anchor='e')
        step = (width - margin - 20) / len(labels)
        for i, label in enumerate(labels):
            pos = neg = 0
            self.canvas.create_text(margin + (i+.5)*step, height-20, text=label)
            for j, (name, values) in enumerate(series.items()):
                value = float(values[label])
                if self.mode.get() == 'Impilate':
                    base = pos if value >= 0 else neg
                    if value >= 0: pos += value
                    else: neg += value
                    center = margin+(i+.5)*step
                    left, right = center-min(24, step*.35), center+min(24, step*.35)
                else:
                    base = 0
                    bar_width = min(24, max(1, (step-12)/len(series)))
                    left = margin+(i+.5)*step-len(series)*bar_width/2+j*bar_width
                    right = left+bar_width
                item = self.canvas.create_rectangle(left, zero-base*scale, right, zero-(base+value)*scale,
                    fill=self.colors[name], outline='white')
                self.canvas.tag_bind(item, '<Enter>', lambda e, n=name, l=label, v=values[label]: self.hover.configure(text=f'{n} · {l} · {money(v, currency)}'))


def main():
    try:
        app = UI2(synthetic())
    except (ImportError, RuntimeError, tk.TclError):
        raise SystemExit('Avvio non disponibile. Installa sv-ttk nel venv e verifica Tcl/Tk e display.')
    app.mainloop()

if __name__ == '__main__':
    main()
