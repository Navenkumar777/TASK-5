from flask import Flask, render_template, jsonify
import sqlite3

app = Flask(__name__)

def init_db():
    conn = sqlite3.connect('team.db')
    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS team(
            id INTEGER PRIMARY KEY,
            name TEXT,
            available INTEGER DEFAULT 0
        )
    ''')

    members = ['John','Alice','David','Emma']

    for member in members:
        cur.execute(
            'INSERT OR IGNORE INTO team(id,name,available) VALUES((SELECT COALESCE(MAX(id),0)+1 FROM team),?,0)',
            (member,)
        )

    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/members')
def members():
    conn = sqlite3.connect('team.db')
    cur = conn.cursor()

    cur.execute('SELECT * FROM team')

    data = []
    for row in cur.fetchall():
        data.append({
            "id": row[0],
            "name": row[1],
            "available": bool(row[2])
        })

    conn.close()
    return jsonify(data)

@app.route('/toggle/<int:id>', methods=['POST'])
def toggle(id):
    conn = sqlite3.connect('team.db')
    cur = conn.cursor()

    cur.execute('''
        UPDATE team
        SET available = CASE
            WHEN available = 1 THEN 0
            ELSE 1
        END
        WHERE id = ?
    ''',(id,))

    conn.commit()
    conn.close()

    return jsonify({"message":"Updated"})

if __name__ == '__main__':
    app.run(debug=True)
