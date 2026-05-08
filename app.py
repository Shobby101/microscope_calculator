from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from datetime import datetime
import os
import psycopg2

# Import your calculation logic from calc_core.py
from calc_core import MAGNIFICATION, UNITS, calculate_real_size

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

DB_NAME = "microscope.db"

# ---------- Database functions ----------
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

def save_calculation(username, measured_mm, real_mm, unit):
    conn = sqlite3.connect(DB_NAME)
    conn.execute(
        'INSERT INTO calculations (username, measured_mm, real_mm, unit, timestamp) VALUES (?, ?, ?, ?, ?)',
        (username, measured_mm, real_mm, unit, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()

def get_all_calculations():
    conn = sqlite3.connect(DB_NAME)
    cur = conn.execute('SELECT id, username, measured_mm, real_mm, unit, timestamp FROM calculations ORDER BY timestamp DESC')
    rows = cur.fetchall()
    conn.close()
    return rows

def delete_calculation(calc_id):
    conn = sqlite3.connect(DB_NAME)
    conn.execute('DELETE FROM calculations WHERE id = ?', (calc_id,))
    conn.commit()
    conn.close()
# ----------------------------------------

# ---------- Routes ----------
@app.route('/', methods=['GET', 'POST'])
def index():
    result = None
    breakdown = None
    if request.method == 'POST':
        username = request.form['username']
        measured_mm = float(request.form['measured_mm'])
        microscope = request.form['microscope']
        unit = request.form['unit']

        # Image upload (just save it, not used in calculation)
        file = request.files.get('image')
        if file and file.filename != '':
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], file.filename))

        # Perform calculation using your existing function
        real_size, breakdown_text = calculate_real_size(measured_mm, microscope, unit)
        save_calculation(username, measured_mm, real_size, unit)

        result = f"{real_size:.6f} {unit}"
        breakdown = breakdown_text

    return render_template('index.html',
                           microscopes=MAGNIFICATION.keys(),
                           units=UNITS.keys(),
                           result=result,
                           breakdown=breakdown)

@app.route('/history')
def history():
    records = get_all_calculations()
    return render_template('history.html', records=records)

@app.route('/delete/<int:calc_id>')
def delete(calc_id):
    delete_calculation(calc_id)
    return redirect(url_for('history'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)