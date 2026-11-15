"""Verifiche runtime senza display, solo archivio sintetico temporaneo."""
from decimal import Decimal
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
from prototypes.ui.sample_data import build_fixture, read_fixture, synthetic_snapshot
from prototypes.ui.presentation import filter_rows, label_for_balance, period_bounds
from datetime import date


class FixtureTests(unittest.TestCase):
    def test_balances_and_filters(self):
        s = synthetic_snapshot()
        summaries = {r['name']: r for r in s.summaries}
        eur, chf = summaries['Revolut EUR'], summaries['Revolut CHF']
        self.assertEqual((eur['balance'], eur['bank_balance']), (Decimal('2309.70'), Decimal('3429.70')))
        self.assertEqual((chf['balance'], chf['bank_balance']), (Decimal('144.00'), Decimal('644.00')))
        self.assertEqual(eur['bank_balance'] - eur['balance'], Decimal('1120.00'))
        self.assertEqual(label_for_balance(chf, s.reconciliations[chf['id']])[1:], (Decimal('644.00'), 'Riconciliato'))
        self.assertEqual(len(s.movements), 9)
        self.assertEqual(len(filter_rows(s.movements, status='in_attesa')), 2)
        self.assertEqual(len(filter_rows(s.movements, account='Revolut CHF')), 2)
        self.assertEqual(len(filter_rows(s.movements, search='pos bar')), 1)
        start, end = period_bounds('Questo mese', date(2026, 12, 1))
        self.assertEqual(filter_rows(s.movements, start=start, end=end), [])
        self.assertEqual(len(filter_rows(s.movements)), 9)

    def test_connections_are_explicit_and_readonly(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'campione-ui1.sqlite3'
            build_fixture(path)
            original = path.read_bytes()
            connect = sqlite3.connect
            connections = []
            def checked(target, *args, **kwargs):
                self.assertEqual(target, path.absolute().as_uri() + '?mode=ro')
                db = connect(target, *args, **kwargs)
                with self.assertRaises(sqlite3.OperationalError):
                    db.execute('CREATE TABLE forbidden(x)')
                connections.append(target)
                return db
            with patch('sqlite3.connect', side_effect=checked):
                read_fixture(path)
            self.assertEqual(len(connections), 1)
            self.assertEqual(original, path.read_bytes())
