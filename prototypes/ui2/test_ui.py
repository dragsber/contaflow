import tkinter as tk
import unittest
from unittest.mock import patch
from prototypes.ui2.data import synthetic
from prototypes.ui2.run import UI2


class UITests(unittest.TestCase):
    def test_controls_and_resize(self):
        try:
            probe = tk.Tk()
            probe.destroy()
        except tk.TclError as error:
            self.skipTest(str(error))
        app = UI2(synthetic())
        self.addCleanup(app.destroy)
        app.show_screen('placeholder', 'Budget e report')
        self.assertEqual(app.active, 'chart')
        self.assertIn('Scegli una valuta', app.info.cget('text'))
        app.account_var.set('Revolut CHF')
        self.assertEqual(app.currency.get(), 'CHF')
        self.assertTrue(app.canvas.find_all())
        self.assertEqual(app.preset, 'Ultimi 3 mesi')
        self.assertNotIn('Stipendio', app.series_vars)
        app.direction.set('Entrambe')
        self.assertIn('Stipendio', app.series_vars)
        app.account_var.set('Tutti i conti')
        self.assertEqual(app.currency.get(), '')
        app.currency.set('CHF')
        app.start.set('31/02/2026')
        self.assertEqual(app.preset, 'Personalizzato')
        self.assertIn('Data non valida', app.info.cget('text'))
        app.all_history()
        app.granularity.set('Settimane ISO')
        app.mode.set('Impilate')
        for var in app.series_vars.values():
            var.set(False)
        app.draw()
        self.assertIn('Nessuna serie', app.info.cget('text'))
        for size in ('900x620', '1120x760'):
            app.geometry(size)
            app.update_idletasks()
        with patch('prototypes.ui2.run.filedialog.askopenfilename', return_value='fake'), patch('prototypes.ui2.run.messagebox.askyesno', return_value=False), patch('prototypes.ui2.run.load') as load:
            app.open_copy()
            load.assert_not_called()
        app.show_screen('movements')
        self.assertEqual(app.active, 'movements')


class CalendarTests(unittest.TestCase):
    def test_popup_keyboard_selection_and_escape(self):
        from datetime import date
        from prototypes.ui2.calendar_popup import CalendarPopup
        try:
            root = tk.Tk()
        except tk.TclError as error:
            self.skipTest(str(error))
        self.addCleanup(root.destroy)
        chosen = []
        popup = CalendarPopup(root, date(2024,1,31), chosen.append)
        popup.move_month(1)
        self.assertEqual(popup.selected, date(2024,2,29))
        popup.move_day(1)
        self.assertEqual(popup.selected, date(2024,3,1))
        popup.confirm()
        self.assertEqual(chosen, [date(2024,3,1)])
        popup = CalendarPopup(root, date(2024,1,1), chosen.append)
        root.update()
        popup.event_generate('<Escape>')
        root.update()
        self.assertFalse(popup.winfo_exists())
