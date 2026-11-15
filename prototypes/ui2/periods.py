"""Date e geometria senza dipendenze grafiche o accesso ai dati."""
import calendar
from datetime import date, timedelta
import re

PRESETS = ('Questo mese', 'Ultime 4 settimane', 'Ultimi 3 mesi', 'Ultimi 12 mesi', 'Tutto lo storico', 'Personalizzato')


def parse_day(text):
    if not re.fullmatch(r'\d{2}/\d{2}/\d{4}', text):
        raise ValueError('Usa date GG/MM/AAAA')
    day, month, year = map(int, text.split('/'))
    try:
        return date(year, month, day)
    except ValueError as error:
        raise ValueError('Data non valida') from error


def bounds(label, today, days=()):
    if label == 'Tutto lo storico':
        return min(days, default=None), max(days, default=None), False
    if label == 'Questo mese':
        first = today.replace(day=1)
    elif label == 'Ultime 4 settimane':
        first = today - timedelta(days=27)
    elif label in ('Ultimi 3 mesi', 'Ultimi 12 mesi'):
        months = 2 if label == 'Ultimi 3 mesi' else 11
        index = today.year * 12 + today.month - 1 - months
        first = date(index // 12, index % 12 + 1, 1)
    else:
        raise ValueError('Periodo non previsto')
    if days and not any(first <= d <= today for d in days):
        return min(days), max(days), True
    return first, today, False


def shift_month(day, delta):
    index = day.year * 12 + day.month - 1 + delta
    year, month = index // 12, index % 12 + 1
    return date(year, month, min(day.day, calendar.monthrange(year, month)[1]))


def plot_width(viewport, periods):
    return max(viewport, 155 + periods * 68)
