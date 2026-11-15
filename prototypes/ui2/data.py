"""Lettura esplicita senza Store, migrazioni o percorso personale predefinito."""
from pathlib import Path
import sqlite3
import tempfile
from prototypes.ui.sample_data import build_fixture, read_fixture
from services.register import movements


def load(path):
    path = Path(path).resolve(strict=True)
    db = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True)
    db.row_factory = sqlite3.Row
    try:
        db.execute('PRAGMA query_only=ON')
        if db.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
            raise ValueError('Archivio non integro')
        from db.migrations import schema_version, LATEST_SCHEMA_VERSION
        if schema_version(db) != LATEST_SCHEMA_VERSION:
            raise ValueError('Schema incompatibile: consulta una copia già aggiornata; nessuna migrazione automatica')
        rows = [dict(r) for r in movements(db)]
        types = {r['id']: r['category_type'] for r in db.execute('SELECT id,category_type FROM categories')}
        for row in rows:
            row['category_type'] = types.get(row['category_id'])
    finally:
        db.close()
    snapshot = read_fixture(path)
    snapshot.movements = rows
    return snapshot


def synthetic():
    with tempfile.TemporaryDirectory(prefix='contaflow-ui2-') as folder:
        path = Path(folder) / 'campione-ui1.sqlite3'
        build_fixture(path)
        return load(path)
