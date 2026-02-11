import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import pandas as pd
import sqlalchemy

# DB-Verbindung (wie in import_log.py)
db_path = 'import_log.db'
engine = sqlalchemy.create_engine(f'sqlite:///{db_path}')

def get_imports():
    return pd.read_sql('SELECT * FROM import_log ORDER BY import_time DESC', engine)

def delete_import(import_id):
    with engine.connect() as conn:
        conn.execute(
            sqlalchemy.text('DELETE FROM import_log WHERE id = :import_id'),
            {'import_id': import_id}
        )

def refresh_table(tree):
    for row in tree.get_children():
        tree.delete(row)
    df = get_imports()
    for _, row in df.iterrows():
        tree.insert('', 'end', values=(row['id'], row['filename'], row['import_time'], row.get('user', '')))

def on_delete(tree):
    selected = tree.selection()
    if not selected:
        messagebox.showinfo('Hinweis', 'Bitte einen Eintrag auswählen!')
        return
    item = tree.item(selected[0])
    import_id = item['values'][0]
    if messagebox.askyesno('Löschen bestätigen', f'Import mit ID {import_id} wirklich löschen?'):
        delete_import(import_id)
        refresh_table(tree)

root = tk.Tk()
root.title('Importierte Excel-Listen verwalten')

frame = ttk.Frame(root)
frame.pack(fill='both', expand=True)

cols = ('ID', 'Dateiname', 'Importzeit', 'Benutzer')
tree = ttk.Treeview(frame, columns=cols, show='headings')
for col in cols:
    tree.heading(col, text=col)
    tree.column(col, width=120)
tree.pack(side='left', fill='both', expand=True)

scrollbar = ttk.Scrollbar(frame, orient='vertical', command=tree.yview)
tree.configure(yscroll=scrollbar.set)
scrollbar.pack(side='right', fill='y')

btn_delete = ttk.Button(root, text='Ausgewählten Import löschen', command=lambda: on_delete(tree))
btn_delete.pack(pady=10)

refresh_table(tree)
root.mainloop()
