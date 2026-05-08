import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import sqlite3
from datetime import datetime
# Constants (same MAGNIFICATION, UNITS as before)
MAGNIFICATION = {
    "Light microscope": 1000,
    "Scanning electron microscope": 10000,
    "Transmission electron microscope": 50000
}
UNITS = {"nm": 1e6, "µm": 1000, "mm": 1, "cm": 0.1, "m": 0.001}
DB_NAME = "microscope.db"

# Database functions (simplified)
def init_db():
    conn = sqlite3.connect(DB_NAME)
    conn.execute('''CREATE TABLE IF NOT EXISTS calculations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT, measured_mm REAL, real_mm REAL, unit TEXT, timestamp TEXT)''')
    conn.commit()
    conn.close()

def save_calc(username, measured_mm, real_mm, unit):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('INSERT INTO calculations (username, measured_mm, real_mm, unit, timestamp) VALUES (?,?,?,?,?)',
                 (username, measured_mm, real_mm, unit, datetime.now().isoformat()))
    conn.commit()
    conn.close()

def get_all_calcs():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.execute('SELECT id, username, measured_mm, real_mm, unit, timestamp FROM calculations ORDER BY timestamp DESC')
    rows = cur.fetchall()
    conn.close()
    return rows

def delete_calc(calc_id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('DELETE FROM calculations WHERE id = ?', (calc_id,))
    conn.commit()
    conn.close()

# GUI Class
class MicroscopeApp:
    def __init__(self, root):
        self.root = root
        root.title("Microscope Specimen Size Calculator")
        root.geometry("600x500")
        init_db()

        # Variables
        self.username = tk.StringVar()
        self.measured_mm = tk.DoubleVar()
        self.microscope = tk.StringVar(value="Light microscope")
        self.unit = tk.StringVar(value="mm")
        self.image_path = None

        # Username
        tk.Label(root, text="Username:").grid(row=0, column=0, sticky='e', padx=5, pady=5)
        tk.Entry(root, textvariable=self.username).grid(row=0, column=1, sticky='w')

        # Image upload
        tk.Label(root, text="Specimen Image:").grid(row=1, column=0, sticky='e', padx=5)
        tk.Button(root, text="Browse", command=self.browse_image).grid(row=1, column=1, sticky='w')
        self.img_label = tk.Label(root, text="No image selected")
        self.img_label.grid(row=1, column=2, padx=5)

        # Measured size
        tk.Label(root, text="Measured size (mm):").grid(row=2, column=0, sticky='e', padx=5)
        tk.Entry(root, textvariable=self.measured_mm).grid(row=2, column=1, sticky='w')

        # Microscope dropdown
        tk.Label(root, text="Microscope type:").grid(row=3, column=0, sticky='e', padx=5)
        ttk.Combobox(root, textvariable=self.microscope, values=list(MAGNIFICATION.keys()), state="readonly").grid(row=3, column=1, sticky='w')

        # Unit dropdown
        tk.Label(root, text="Output unit:").grid(row=4, column=0, sticky='e', padx=5)
        ttk.Combobox(root, textvariable=self.unit, values=list(UNITS.keys()), state="readonly").grid(row=4, column=1, sticky='w')

        # Calculate button
        tk.Button(root, text="Calculate", command=self.calculate).grid(row=5, column=0, columnspan=2, pady=10)

        # Result display
        self.result_text = tk.Text(root, height=10, width=70)
        self.result_text.grid(row=6, column=0, columnspan=3, padx=10, pady=5)

        # History button
        tk.Button(root, text="View History", command=self.show_history).grid(row=7, column=0, columnspan=2)

    def browse_image(self):
        filename = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif")])
        if filename:
            self.image_path = filename
            self.img_label.config(text=filename.split("/")[-1])
            # show thumbnail
            img = Image.open(filename)
            img.thumbnail((80,80))
            photo = ImageTk.PhotoImage(img)
            self.img_label.config(image=photo)
            self.img_label.image = photo

    def calculate(self):
        try:
            username = self.username.get().strip()
            if not username:
                messagebox.showerror("Error", "Username required")
                return
            measured = self.measured_mm.get()
            if measured <= 0:
                messagebox.showerror("Error", "Measured size must be positive")
                return
            micro = self.microscope.get()
            factor = MAGNIFICATION[micro]
            real_mm = measured / factor
            unit = self.unit.get()
            conv = UNITS[unit]
            real_converted = real_mm / conv

            # Save to DB
            save_calc(username, measured, real_converted, unit)

            # Build breakdown
            breakdown = (f"Measured: {measured} mm\nMicroscope: {micro} ({factor}x)\n"
                         f"Real size in mm = {measured} / {factor} = {real_mm:.6f} mm\n"
                         f"Converted to {unit}: {real_mm:.6f} mm / {conv} = {real_converted:.6f} {unit}")
            self.result_text.delete(1.0, tk.END)
            self.result_text.insert(tk.END, breakdown)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_history(self):
        win = tk.Toplevel(self.root)
        win.title("Calculation History")
        tree = ttk.Treeview(win, columns=("ID", "User", "Measured (mm)", "Real size", "Unit", "Time"), show="headings")
        for col in tree["columns"]:
            tree.heading(col, text=col)
        tree.pack(fill=tk.BOTH, expand=True)

        rows = get_all_calcs()
        for row in rows:
            tree.insert("", tk.END, values=row)

        def delete_selected():
            selected = tree.selection()
            if selected:
                item = tree.item(selected[0])
                calc_id = item['values'][0]
                delete_calc(calc_id)
                win.destroy()
                self.show_history()  # refresh
        tk.Button(win, text="Delete Selected", command=delete_selected).pack(pady=5)

if __name__ == "__main__":
    root = tk.Tk()
    app = MicroscopeApp(root)
    root.mainloop()