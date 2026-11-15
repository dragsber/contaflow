from datetime import date
import unittest
from prototypes.ui2.periods import bounds, parse_day, shift_month, plot_width


class PeriodTests(unittest.TestCase):
    def test_dynamic_presets_cross_year(self):
        today = date(2027, 1, 15)
        self.assertEqual(bounds('Ultimi 3 mesi', today)[:2], (date(2026,11,1),today))
        self.assertEqual(bounds('Ultimi 12 mesi', today)[0],date(2026,2,1))
        self.assertEqual(bounds('Ultime 4 settimane', today)[0],date(2026,12,19))
        self.assertEqual(bounds('Questo mese',today)[0],date(2027,1,1))

    def test_fallback_and_empty(self):
        days=[date(2020,12,31),date(2021,1,1)]
        self.assertEqual(bounds('Ultimi 3 mesi',date(2027,1,1),days),(days[0],days[1],True))
        self.assertEqual(bounds('Tutto lo storico',date.today(),[]),(None,None,False))
        self.assertFalse(bounds('Questo mese',date(2021,1,10),days)[2])

    def test_strict_dates_calendar_navigation(self):
        self.assertEqual(parse_day('29/02/2024'),date(2024,2,29))
        for invalid in ('29/02/2025','1/01/2026','2026-01-01','01/13/2026','01/01/0000','01/01/2026 '):
            with self.assertRaises(ValueError): parse_day(invalid)
        self.assertEqual(shift_month(date(2024,1,31),1),date(2024,2,29))
        self.assertEqual(shift_month(date(2024,2,29),12),date(2025,2,28))
        self.assertEqual(shift_month(date(2024,1,1),-1),date(2023,12,1))

    def test_adaptive_width(self):
        for n in (1,3,6):
            self.assertEqual(plot_width(900,n),900)
        self.assertEqual(plot_width(900,100),6955)
