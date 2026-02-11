# flights_db.py
# Erstellt und verwaltet eine Flugdatenbank (z.B. als SQLite oder PostgreSQL-Tabelle)
import pandas as pd
import sqlalchemy
import os

# Datenbankverbindung (hier SQLite als Beispiel, für PostgreSQL bitte anpassen)
db_path = 'flights.db'
engine = sqlalchemy.create_engine(f'sqlite:///{db_path}')

def create_flight_table():
    with engine.connect() as conn:
        conn.execute('''
            CREATE TABLE IF NOT EXISTS flights (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                code_2letter TEXT NOT NULL,
                flight_number TEXT NOT NULL,
                destination TEXT,
                UNIQUE(code_2letter, flight_number)
            )
        ''')
        print('Tabelle flights erstellt (falls nicht vorhanden).')

def add_or_update_flight(code_2letter, flight_number, destination=None):
    with engine.connect() as conn:
        conn.execute(
            sqlalchemy.text('''
                INSERT INTO flights (code_2letter, flight_number, destination) VALUES (:code, :flight, :dest)
                ON CONFLICT(code_2letter, flight_number) DO UPDATE SET destination=excluded.destination
            '''),
            {'code': code_2letter, 'flight': flight_number, 'dest': destination}
        )
        print(f'Flug {code_2letter} {flight_number} mit Destination {destination} hinzugefügt/aktualisiert.')

def list_flights():
    df = pd.read_sql('SELECT * FROM flights', engine)
    print(df)

if __name__ == '__main__':
    create_flight_table()
    # Beispiel: Flug hinzufügen
    add_or_update_flight('EW', '602', 'FRA')
    add_or_update_flight('XQ', '786', 'AYT')
    # Flüge anzeigen
    list_flights()
