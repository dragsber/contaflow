from datetime import date
from decimal import Decimal
from pathlib import Path
import sqlite3
import tempfile
import unittest
from prototypes.ui2.data import load, synthetic
from prototypes.ui2.history import aggregate
from prototypes.ui.sample_data import build_fixture
from services.subcategories import report


class HistoryTests(unittest.TestCase):
    def test_oracle_and_readonly(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'campione-ui1.sqlite3'
            build_fixture(path)
            before = path.read_bytes()
            snapshot = load(path)
            db = sqlite3.connect(path.as_uri()+'?mode=ro', uri=True)
            db.row_factory = sqlite3.Row
            try:
                actual = report(db, '2026-11-01', '2026-11-30')
            finally:
                db.close()
            for currency in ('EUR', 'CHF'):
                labels, series, fees = aggregate(snapshot.movements, currency=currency)
                expected = {r['category']: r['actual'] for r in actual if r['type']=='subtotale_categoria' and r['currency']==currency}
                for name, value in expected.items():
                    self.assertEqual(sum(series.get(name, {}).values()), value)
            self.assertEqual(before, path.read_bytes())

    def test_iso_year_gaps_partial_and_precision(self):
        row = synthetic().movements[0]
        rows = [dict(row, occurred_at=day, amount=amount, fee='0.01', currency='EUR', category='Test',
                     category_type='uscita', classification_status='classificato', accounting_nature='ordinario')
                for day, amount in [('2020-12-31','-0.10'),('2021-01-01','-0.20'),('2021-03-01','0.05')]]
        labels, series, fees = aggregate(rows,currency='EUR',weekly=True)
        self.assertEqual(labels[0], '2020-W53')
        self.assertEqual(series['Test']['2020-W53'], Decimal('-0.30'))
        labels, series, fees = aggregate(rows,currency='EUR')
        self.assertEqual(series['Test']['2021-02'], 0)
        self.assertEqual(fees, Decimal('0.03'))
        self.assertEqual(sum(aggregate(rows,currency='EUR',start='2021-01-01',end='2021-01-01')[1]['Test'].values()), Decimal('-0.20'))

    def test_filters_and_exclusions_refunds(self):
        base = synthetic().movements[0]
        rows = [dict(base, category='Demo', category_type='uscita', amount=amount, fee='0.20',
                     currency=currency, account=account, accounting_nature=nature,
                     classification_status=state) for amount,currency,account,nature,state in (
            ('-10','EUR','A','ordinario','classificato'),
            ('5','EUR','A','rimborso','classificato'),
            ('-50','EUR','A','trasferimento','classificato'),
            ('-40','EUR','A','ordinario','escluso'),
            ('-30','CHF','B','ordinario','classificato'),
        )]
        self.assertEqual(sum(aggregate(rows,currency='EUR')[1]['Demo'].values()), Decimal('-5'))
        self.assertEqual(sum(aggregate(rows,currency='CHF')[1]['Demo'].values()), Decimal('-30'))
        self.assertEqual(aggregate(rows,currency='EUR')[2], Decimal('0.80'))
        self.assertEqual(aggregate(rows,currency='EUR',categories=set())[1], {})
        self.assertEqual(aggregate(rows,currency='CHF',account='A')[1], {})
        with self.assertRaises(ValueError): aggregate(rows,currency='')
        with self.assertRaises(ValueError): aggregate(rows,currency='EUR',start='2027-01-01',end='2026-01-01')

    def test_empty_and_long_history(self):
        self.assertEqual(aggregate([],currency='EUR'), ([],{},Decimal(0)))
        labels, series, fees = aggregate([],currency='EUR',start='2000-01-01',end='2030-12-31')
        self.assertEqual(len(labels), 372)
        self.assertEqual(series,{})

    def test_incompatible_copy(self):
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)/'bad.sqlite3'
            path.write_bytes(b'not sqlite')
            with self.assertRaises(sqlite3.Error): load(path)
            self.assertEqual(path.read_bytes(),b'not sqlite')
