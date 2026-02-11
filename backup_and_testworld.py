# backup_and_testworld.py
"""
Universelles Backup- und Testworld-Skript für Python-Projekte.
- Backup: Alle 15 Minuten, wenn aktiv, werden alle Dateien im Workspace gesichert.
- Testworld: Snapshot aller Dateien, Änderungen werden protokolliert und können zurückgesetzt werden.
- Kann in jedem Workspace eingesetzt werden.
"""
import os
import shutil
import time
import threading
from datetime import datetime
import zipfile

BACKUP_DIR = os.path.join('Backup', 'PRMStatistik_V2_Ground')
TESTWORLD_DIR = 'Testworld_Snapshot'
BACKUP_INTERVAL = 900  # 15 Minuten in Sekunden

backup_active = True
backup_thread = None

def get_workspace_files(root_dir):
    files = []
    for dirpath, _, filenames in os.walk(root_dir):
        for fname in filenames:
            if fname.endswith('.py') or fname.endswith('.json') or fname.endswith('.xlsx'):
                files.append(os.path.join(dirpath, fname))
    return files

def make_backup(root_dir):
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    backup_zip_path = os.path.join(root_dir, BACKUP_DIR, f'backup_{timestamp}.zip')
    os.makedirs(os.path.join(root_dir, BACKUP_DIR), exist_ok=True)
    with zipfile.ZipFile(backup_zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for f in get_workspace_files(root_dir):
            rel = os.path.relpath(f, root_dir)
            zipf.write(f, rel)
    print(f'Backup als ZIP erstellt: {backup_zip_path}')


def backup_loop(root_dir):
    while backup_active:
        make_backup(root_dir)
        time.sleep(BACKUP_INTERVAL)


def start_backup(root_dir):
    global backup_active, backup_thread
    backup_active = True
    backup_thread = threading.Thread(target=backup_loop, args=(root_dir,), daemon=True)
    backup_thread.start()
    print('Backup-Routine gestartet.')


def stop_backup():
    global backup_active
    backup_active = False
    print('Backup-Routine gestoppt.')


def start_testworld(root_dir):
    stop_backup()
    snapshot_path = os.path.join(root_dir, TESTWORLD_DIR)
    if os.path.exists(snapshot_path):
        shutil.rmtree(snapshot_path)
    os.makedirs(snapshot_path, exist_ok=True)
    for f in get_workspace_files(root_dir):
        rel = os.path.relpath(f, root_dir)
        dest = os.path.join(snapshot_path, rel)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        shutil.copy2(f, dest)
    print('Testworld gestartet. Snapshot erstellt.')


def crush_testworld(root_dir):
    snapshot_path = os.path.join(root_dir, TESTWORLD_DIR)
    if not os.path.exists(snapshot_path):
        print('Kein Testworld-Snapshot vorhanden.')
        return
    for dirpath, _, filenames in os.walk(snapshot_path):
        for fname in filenames:
            src = os.path.join(dirpath, fname)
            rel = os.path.relpath(src, snapshot_path)
            dest = os.path.join(root_dir, rel)
            shutil.copy2(src, dest)
    print('Testworld zurückgesetzt. Alle Änderungen verworfen.')
    shutil.rmtree(snapshot_path)
    start_backup(root_dir)


def end_testworld(root_dir):
    snapshot_path = os.path.join(root_dir, TESTWORLD_DIR)
    if os.path.exists(snapshot_path):
        shutil.rmtree(snapshot_path)
    print('Testworld beendet. Änderungen bleiben erhalten.')
    start_backup(root_dir)


if __name__ == '__main__':
    # Beispiel für CLI-Steuerung
    import sys
    root_dir = os.path.dirname(os.path.abspath(__file__))
    if len(sys.argv) == 1:
        print('Nutze: python backup_and_testworld.py [start_backup|stop_backup|starte_testworld|crush_testworld|end_testworld]')
    elif sys.argv[1] == 'start_backup':
        start_backup(root_dir)
        input('Backup läuft. Enter zum Beenden...')
        stop_backup()
    elif sys.argv[1] == 'stop_backup':
        stop_backup()
    elif sys.argv[1] == 'starte_testworld':
        start_testworld(root_dir)
    elif sys.argv[1] == 'crush_testworld':
        crush_testworld(root_dir)
    elif sys.argv[1] == 'end_testworld':
        end_testworld(root_dir)
    else:
        print('Unbekannter Befehl.')
