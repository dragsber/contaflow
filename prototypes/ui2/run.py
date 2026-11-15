"""UI-2 avviabile: sv-ttk, archivio sintetico o copia scelta e confermata."""
from datetime import date
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from prototypes.ui.run import UI1
from prototypes.ui.presentation import money
from prototypes.ui2.data import synthetic, load
from prototypes.ui2.history import aggregate


class UI2(UI1):
    def __init__(self, snapshot):
        self.ready = False
        super().__init__(snapshot, 'sv-ttk', reference_date=max(
            (date.fromisoformat(r['occurred_at'][:10]) for r in snapshot.movements), default=date.today()))
        self.title('ContaFlow UI-2 · consultazione · DATI SINTETICI')
        self.chart_page = ttk.Frame(self.container)
        self.chart_page.columnconfigure(0, weight=1)
        self.chart_page.rowconfigure(4, weight=1)
        self.currency = tk.StringVar()
        self.granularity = tk.StringVar(value='Mesi')
        self.start = tk.StringVar()
        self.end = tk.StringVar()
        self.mode = tk.StringVar(value='Raggruppate')
        self.series_vars = {}
        controls = ttk.Frame(self.chart_page)
        controls.grid(row=0, column=0, sticky='ew')
        for index, (label, var, values) in enumerate((
            ('Conto', self.account_var, self.account_names),
            ('Valuta', self.currency, ('', 'EUR', 'CHF')),
            ('Periodo', self.granularity, ('Mesi', 'Settimane ISO')),
            ('Colonne', self.mode, ('Raggruppate', 'Impilate')),
        )):
            ttk.Label(controls, text=label).grid(row=0, column=index)
            ttk.Combobox(controls, textvariable=var, values=values, state='readonly', width=18).grid(row=1, column=index)
        dates = ttk.Frame(self.chart_page)
        dates.grid(row=1, column=0, sticky='ew')
        for label, var in (('Dal (AAAA-MM-GG)', self.start), ('Al', self.end)):
            ttk.Label(dates, text=label).pack(side='left')
            ttk.Entry(dates, textvariable=var, width=12).pack(side='left')
        ttk.Button(dates, text='Tutto lo storico', command=self.all_history).pack(side='left')
        ttk.Button(dates, text='Consulta copia…', command=self.open_copy).pack(side='left')
        legend_shell = ttk.Frame(self.chart_page)
        legend_shell.grid(row=2, column=0, sticky='ew')
        self.legend_canvas = tk.Canvas(legend_shell, height=65)
        self.legend_canvas.pack(fill='x')
        self.legend = ttk.Frame(self.legend_canvas)
        self.legend_canvas.create_window(0, 0, anchor='nw', window=self.legend)
        bar = ttk.Scrollbar(legend_shell, orient='horizontal', command=self.legend_canvas.xview)
        bar.pack(fill='x')
        self.legend_canvas.configure(xscrollcommand=bar.set)
        self.info = ttk.Label(self.chart_page, wraplength=650)
        self.info.grid(row=3, column=0, sticky='ew')
        self.canvas = tk.Canvas(self.chart_page, background='white')
        self.canvas.grid(row=4, column=0, sticky='nsew')
        scroll = ttk.Scrollbar(self.chart_page, orient='horizontal', command=self.canvas.xview)
        scroll.grid(row=5, column=0, sticky='ew')
        self.canvas.configure(xscrollcommand=scroll.set)
        self.canvas.bind('<Configure>', lambda e: self.draw())
        self._legend()
        for var in (self.account_var, self.currency, self.granularity, self.start, self.end, self.mode):
            var.trace_add('write', lambda *_: self.draw())
        self.ready = True
        self.draw()

    def _legend(self):
        for child in self.legend.winfo_children():
            child.destroy()
        self.series_vars = {}
        for category in sorted({r['category'] for r in self.snapshot.movements if r['category']}):
            var = tk.BooleanVar(value=True)
            self.series_vars[category] = var
            ttk.Checkbutton(self.legend, text=category, variable=var, command=self.draw).pack(side='left')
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
        self.start.set('')
        self.end.set('')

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
        if not self.ready:
            return
        self.canvas.delete('all')
        account = None if self.account_var.get() == 'Tutti i conti' else self.account_var.get()
        currency = next((a['currency'] for a in self.snapshot.accounts if a['name'] == account), self.currency.get())
        if account and self.currency.get() != currency:
            self.currency.set(currency)
            return
        try:
            labels, series, fees = aggregate(self.snapshot.movements, currency=currency, account=account,
                start=self.start.get(), end=self.end.get(), weekly=self.granularity.get() == 'Settimane ISO',
                categories={c for c, v in self.series_vars.items() if v.get()})
        except ValueError as error:
            self.info.configure(text=str(error))
            return
        totals = ' · '.join(f'{name}: {money(sum(values.values()), currency)}' for name, values in series.items())
        self.info.configure(text=f'{currency} · Importi firmati, come Consuntivo sottovoci. Commissioni separate: {money(fees, currency)}\n{totals or "Nessuna serie / nessun dato"}')
        width, height = max(self.canvas.winfo_width(), 600), max(self.canvas.winfo_height(), 200)
        width = max(width, 110 + len(labels) * max(90, len(series) * 16))
        self.canvas.configure(scrollregion=(0, 0, width, height))
        if not labels or not series:
            return
        positive = max([sum(max(v[label], 0) for v in series.values()) for label in labels] + [1])
        negative = min([sum(min(v[label], 0) for v in series.values()) for label in labels] + [0])
        scale = (height - 65) / float(positive - negative)
        zero = 20 + float(positive) * scale
        self.canvas.create_line(90, zero, width, zero, fill='#555555')
        for value in (positive, 0, negative):
            self.canvas.create_text(85, 20 + float(positive-value)*scale, text=money(value, currency), anchor='e')
        colors = ('#245ade', '#a73b15', '#22734b', '#79389c', '#876100', '#007b85')
        step = (width - 100) / len(labels)
        for i, label in enumerate(labels):
            pos = neg = 0
            self.canvas.create_text(100 + (i+.5)*step, height-20, text=label)
            for j, (name, values) in enumerate(series.items()):
                value = float(values[label])
                if self.mode.get() == 'Impilate':
                    base = pos if value >= 0 else neg
                    if value >= 0: pos += value
                    else: neg += value
                    left, right = 100+i*step+10, 100+(i+1)*step-10
                else:
                    base = 0
                    left = 100+i*step+10+j*(step-20)/len(series)
                    right = left+(step-20)/len(series)
                item = self.canvas.create_rectangle(left, zero-base*scale, right, zero-(base+value)*scale,
                    fill=colors[j % len(colors)], outline='white')
                self.canvas.tag_bind(item, '<Enter>', lambda e, n=name, l=label, v=values[label]: self.info.configure(text=f'{n} · {l} · {money(v, currency)}'))


def main():
    try:
        app = UI2(synthetic())
    except (ImportError, RuntimeError, tk.TclError):
        raise SystemExit('Avvio non disponibile. Installa sv-ttk nel venv e verifica Tcl/Tk e display.')
    app.mainloop()

if __name__ == '__main__':
    main()
