# airlines_db.py
# Erstellt und verwaltet eine Airline-Datenbank (z.B. als SQLite oder PostgreSQL-Tabelle)
import pandas as pd
import sqlalchemy
import os

# Datenbankverbindung (hier SQLite als Beispiel, für PostgreSQL bitte anpassen)
db_path = 'airlines.db'
engine = sqlalchemy.create_engine(f'sqlite:///{db_path}')

def create_airline_table():
    with engine.connect() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS airlines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code_2letter TEXT UNIQUE NOT NULL,
                airline_name TEXT NOT NULL
            )
        ''')
        print('Tabelle airlines erstellt (falls nicht vorhanden).')

def add_or_update_airline(code_2letter, airline_name):
    with engine.connect() as conn:
        conn.execute(
            sqlalchemy.text('''
                INSERT INTO airlines (code_2letter, airline_name) VALUES (:code, :name)
                ON CONFLICT(code_2letter) DO UPDATE SET airline_name=excluded.airline_name
            '''),
            {'code': code_2letter, 'name': airline_name}
        )
        print(f'Airline {code_2letter} - {airline_name} hinzugefügt/aktualisiert.')

def list_airlines():
    df = pd.read_sql('SELECT * FROM airlines', engine)
    print(df)

if __name__ == '__main__':
    create_airline_table()
    # Beispiel: Airline hinzufügen
    add_or_update_airline('EW', 'Eurowings')
    add_or_update_airline('XQ', 'SunExpress')
    # Airlines anzeigen
    list_airlines()
