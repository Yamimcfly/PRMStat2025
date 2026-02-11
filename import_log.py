# import_log.py
# Protokolliert alle importierten Excel-Dateien für die Auswertung
import pandas as pd
import sqlalchemy
import os
from datetime import datetime

# Datenbankverbindung (hier SQLite als Beispiel, für PostgreSQL bitte anpassen)
db_path = 'import_log.db'
engine = sqlalchemy.create_engine(f'sqlite:///{db_path}')

def create_import_log_table():
    with engine.connect() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS import_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                import_time TEXT NOT NULL,
                user TEXT
            )
        ''')
        print('Tabelle import_log erstellt (falls nicht vorhanden).')

def log_import(filename, user=None):
    with engine.connect() as conn:
        conn.execute(
            sqlalchemy.text('''
                INSERT INTO import_log (filename, import_time, user) VALUES (:filename, :import_time, :user)
            '''),
            {'filename': filename, 'import_time': datetime.now().isoformat(), 'user': user}
        )
        print(f'Import von {filename} protokolliert.')


def list_imports():
    df = pd.read_sql('SELECT * FROM import_log ORDER BY import_time DESC', engine)
    print(df)

def delete_import(import_id):
    with engine.connect() as conn:
        conn.execute(
            sqlalchemy.text('DELETE FROM import_log WHERE id = :import_id'),
            {'import_id': import_id}
        )
        print(f'Import mit ID {import_id} gelöscht.')

if __name__ == '__main__':
    create_import_log_table()
    # Beispiel: Import protokollieren
    log_import('Avtech 06_2025.xlsx', user='admin')
    # Importierte Dateien anzeigen
    list_imports()
    # Beispiel: Import löschen (ID 1)
    # delete_import(1)
