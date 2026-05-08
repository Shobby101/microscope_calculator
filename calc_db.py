import sqlite3
from datetime import datetime

# ---------- Copy constants from calc_core ----------
MAGNIFICATION = {
    "Light microscope": 1000,
    "Scanning electron microscope": 10000,
    "Transmission electron microscope": 50000
}

UNITS = {
    "nm": 1e6,
    "µm": 1000,
    "mm": 1,
    "cm": 0.1,
    "m": 0.001
}
# ---------------------------------------------------

DB_NAME = "microscope.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute('''
        CREATE TABLE IF NOT EXISTS calculations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            measured_mm REAL NOT NULL,
            real_mm REAL NOT NULL,
            unit TEXT NOT NULL,
            timestamp TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

def save_calc(username, measured_mm, real_mm, unit):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('''
        INSERT INTO calculations (username, measured_mm, real_mm, unit, timestamp)
        VALUES (?, ?, ?, ?, ?)
    ''', (username, measured_mm, real_mm, unit, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def view_records():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.execute('SELECT id, username, measured_mm, real_mm, unit, timestamp FROM calculations ORDER BY timestamp DESC')
    rows = cur.fetchall()
    conn.close()
    if not rows:
        print("\nNo records found.")
        return
    print("\n=== Calculation History ===")
    for row in rows:
        print(f"ID:{row[0]} | User:{row[1]} | Measured:{row[2]} mm | Real:{row[3]:.6f} {row[4]} | {row[5]}")
    print()

def delete_record(record_id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('DELETE FROM calculations WHERE id = ?', (record_id,))
    conn.commit()
    conn.close()
    print(f"Record {record_id} deleted.\n")

# ---------- Menu functions (copied from calc_core or define here) ----------
def choose_microscope():
    print("\nMicroscope types:")
    items = list(MAGNIFICATION.items())
    for i, (name, _) in enumerate(items, 1):
        print(f"{i}. {name}")
    while True:
        try:
            choice = int(input("Select number: "))
            if 1 <= choice <= len(items):
                return items[choice-1][0]
        except ValueError:
            pass
        print("Invalid choice, try again.")

def choose_unit():
    print("\nOutput units:")
    items = list(UNITS.keys())
    for i, u in enumerate(items, 1):
        print(f"{i}. {u}")
    while True:
        try:
            choice = int(input("Select number: "))
            if 1 <= choice <= len(items):
                return items[choice-1]
        except ValueError:
            pass
        print("Invalid choice, try again.")
# ---------------------------------------------------------------------------

def main():
    init_db()
    while True:
        print("\n1. Calculate new specimen")
        print("2. View history")
        print("3. Delete a record")
        print("4. Exit")
        choice = input("Choose: ")
        if choice == '1':
            username = input("Enter your username: ").strip()
            if not username:
                print("Username required.")
                continue
            try:
                measured_mm = float(input("Measured size (mm): "))
                if measured_mm <= 0:
                    print("Size must be positive.")
                    continue
            except ValueError:
                print("Please enter a number.")
                continue

            micro = choose_microscope()
            factor = MAGNIFICATION[micro]
            real_mm = measured_mm / factor

            unit = choose_unit()
            conv = UNITS[unit]
            real_converted = real_mm / conv

            print(f"\nReal size: {real_converted:.6f} {unit}")
            save_calc(username, measured_mm, real_converted, unit)
            print("Calculation saved.\n")
        elif choice == '2':
            view_records()
        elif choice == '3':
            rid = input("Enter record ID to delete: ")
            try:
                delete_record(int(rid))
            except ValueError:
                print("Invalid ID.")
        elif choice == '4':
            break
        else:
            print("Invalid option.")

if __name__ == "__main__":
    main()
