import re
def extract_flight_info(flight_str):
    # Entferne Präfixe wie D: oder A:
    if isinstance(flight_str, str):
        match = re.search(r'[A-Z]{1}:([A-Z]{2})\s*(\d+)', flight_str)
        if match:
            return match.group(1), match.group(2)
        # Falls kein Präfix vorhanden, versuche Standardformat
        match2 = re.search(r'([A-Z]{2})\s*(\d+)', flight_str)
        if match2:
            return match2.group(1), match2.group(2)
    return '', ''
import pandas as pd
from datetime import datetime
import os

# Pfad zur Excel-Datei
excel_path = r"Excel Daten/Rohdaten/Avtech 06_2025.xlsx"

def classify_prm(row):
    try:
        op_date = pd.to_datetime(row['Operation Date'])
        req_date = pd.to_datetime(row['Request ID'])  # Annahme: Request ID enthält Datum/Zeit, ggf. anpassen!
        diff_hours = (op_date - req_date).total_seconds() / 3600
        planned_field = str(row.get('Planned / Adhoc', '')).lower()
        if planned_field == 'planned' or diff_hours > 36:
            return 'Planned'
        elif planned_field == 'ad-hoc' or diff_hours <= 36:
            return 'Ad-Hoc'
        else:
            return 'Spätmeldung'
    except Exception:
        return 'Unbekannt'

try:
    df = pd.read_excel(excel_path)
    print("Spaltennamen:")
    print(df.columns.tolist())
    print("Beispielzeilen:")
    print(df.head())

    # PRM-Klassifizierung
    if 'Operation Date' in df.columns and 'Request ID' in df.columns:
        df['PRM_Status'] = df.apply(classify_prm, axis=1)
        print("PRM Status Übersicht:")
        print(df['PRM_Status'].value_counts())

        # Monat und Jahr extrahieren
        df['Monat'] = pd.to_datetime(df['Operation Date']).dt.month
        df['Jahr'] = pd.to_datetime(df['Operation Date']).dt.year


        # Airline 2-Letter-Code und Flugnummer extrahieren
        if 'Flight Number' in df.columns:
            df[['Airline_Code', 'Flight_Number_Only']] = df['Flight Number'].apply(
                lambda x: pd.Series(extract_flight_info(x))
            )
        elif 'Request Airline' in df.columns:
            df['Airline_Code'] = df['Request Airline'].astype(str).str[:2]
            df['Flight_Number_Only'] = ''
        else:
            df['Airline_Code'] = '??'
            df['Flight_Number_Only'] = ''

        # Relevante PRM-Kategorien
        prm_kategorien = ['WCHR', 'WCHS', 'WCHC', 'STCR', 'BLND', 'DEAF', 'DPNA']

        # Übersicht pro Airline, Monat, Jahr, PRM-Status, Kategorie
        gruppen = ['Airline_Code', 'Jahr', 'Monat', 'PRM_Status']

        # Ordner für Ausgaben
        output_dir = 'Excel Daten/Analyse_Output'
        os.makedirs(output_dir, exist_ok=True)

        # Gesamt PRM pro Airline, Monat, Jahr, PRM-Status
        gesamt_prm = df.groupby(gruppen).size().reset_index(name='Anzahl_PRM')
        gesamt_prm.to_excel(os.path.join(output_dir, 'PRM_Gesamt_Uebersicht.xlsx'), index=False)
        print("\nGesamt PRM pro Airline, Monat, Jahr, PRM-Status gespeichert als PRM_Gesamt_Uebersicht.xlsx")

        # Pro Kategorie eigene Datei
        for kategorie in prm_kategorien:
            if kategorie in df.columns:
                auswertung = df.groupby(gruppen)[kategorie].sum().reset_index().rename(columns={kategorie: f'Anzahl_{kategorie}'})
                auswertung.to_excel(os.path.join(output_dir, f'PRM_{kategorie}_Uebersicht.xlsx'), index=False)
                print(f"Auswertung für Kategorie {kategorie} gespeichert als PRM_{kategorie}_Uebersicht.xlsx")
    else:
        print("Notwendige Spalten für PRM-Klassifizierung fehlen.")
except Exception as e:
    print("Fehler beim Einlesen der Excel-Datei:", e)
