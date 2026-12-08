
from flask import Flask, request, jsonify, render_template
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/notes", methods=["POST"])
def add_note():
    data = request.get_json(silent=True) or {}
    note = data.get("text", "")

    if not isinstance(note, str) or not note.strip():
        return jsonify({"error": "Note cannot be empty"}), 400

    created_at = datetime.now().isoformat(timespec="seconds")

    conn = get_db()
    cursor = conn.execute(
        "INSERT INTO notes (text, created_at) VALUES (?, ?)",
        (note.strip(), created_at)
    )
    conn.commit()

    new_note = {
        "id": cursor.lastrowid,
        "text": note.strip(),
        "created_at": created_at
    }

    conn.close()
    return jsonify(new_note), 201

@app.route("/notes", methods=["GET"])
def get_notes():
    conn = get_db()
    notes = conn.execute(
        "SELECT * FROM notes ORDER BY id DESC"
    ).fetchall()
    conn.close()

    return jsonify([dict(note) for note in notes])

@app.route("/notes/<int:note_id>", methods=["PUT"])
def update_note(note_id):
    data = request.get_json(silent=True) or {}
    note = data.get("text", "")

    if not isinstance(note, str) or not note.strip():
        return jsonify({"error": "Note cannot be empty"}), 400

    conn = get_db()
    cursor = conn.execute(
        "UPDATE notes SET text = ? WHERE id = ?",
        (note.strip(), note_id)
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Note not found"}), 404

    conn.close()
    return jsonify({"message": "Note updated successfully"}), 200

@app.route("/notes/<int:note_id>", methods=["DELETE"])
def delete_note(note_id):
    conn = get_db()
    cursor = conn.execute(
        "DELETE FROM notes WHERE id = ?",
        (note_id,)
    )
    conn.commit()

    if cursor.rowcount == 0:
        conn.close()
        return jsonify({"error": "Note not found"}), 404

    conn.close()
    return jsonify({"message": "Note deleted successfully"}), 200

if __name__ == "__main__":
    create_table()
    app.run(debug=True)
