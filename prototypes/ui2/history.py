"""Adattatore di presentazione del Registro: regole del consuntivo sottovoci."""
from datetime import date, timedelta
from decimal import Decimal


def aggregate(rows, *, currency, account=None, start='', end='', weekly=False, categories=None):
    if not currency:
        raise ValueError('Scegli una valuta prima di visualizzare il grafico')
    if currency not in ('EUR', 'CHF'):
        raise ValueError('Valuta non supportata')
    selected = [r for r in rows if r['currency'] == currency and (not account or r['account'] == account)]
    days = [date.fromisoformat(r['occurred_at'][:10]) for r in selected]
    first = date.fromisoformat(start) if start else min(days, default=None)
    last = date.fromisoformat(end) if end else max(days, default=None)
    if first is None or last is None:
        return [], {}, Decimal(0)
    if first > last:
        raise ValueError('La data iniziale deve precedere quella finale')
    def bucket(day):
        if weekly:
            year, week, _ = day.isocalendar()
            return f'{year}-W{week:02}'
        return f'{day.year:04}-{day.month:02}'
    labels = []
    cursor = first
    while cursor <= last:
        label = bucket(cursor)
        if not labels or labels[-1] != label:
            labels.append(label)
        if cursor == date.max:
            break
        cursor += timedelta(days=1)
    series = {r['category']: {label: Decimal(0) for label in labels} for r in selected
              if r['category'] and r.get('category_type') != 'trasferimento'
              and (categories is None or r['category'] in categories)}
    fees = Decimal(0)
    for row in selected:
        day = date.fromisoformat(row['occurred_at'][:10])
        if not first <= day <= last or row['status'] != 'COMPLETATO':
            continue
        fees += Decimal(str(row['fee']))
        if (row['classification_status'] in ('trasferimento', 'escluso')
                or row['accounting_nature'] in ('trasferimento', 'prelievo', 'giroconto', 'escluso')
                or row.get('category_type') == 'trasferimento'):
            continue
        if row['category'] in series:
            series[row['category']][bucket(day)] += Decimal(str(row['amount']))
    return labels, series, fees
