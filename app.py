import sqlite3
import secrets
from functools import wraps
from flask import Flask, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
DB_NAME = "lending.db"

# Simple in-memory token store: {token: username}
ACTIVE_TOKENS = {}


def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authentication required. Provide Bearer token."}), 401
        token = auth_header.split(" ", 1)[1].strip()
        if token not in ACTIVE_TOKENS:
            return jsonify({"error": "Invalid or expired token."}), 401
        return f(*args, **kwargs)
    return decorated


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "Local Lending API is running (Sample/Synthetic Data Only)",
        "endpoints": [
            "POST /register",
            "POST /login",
            "GET /borrowers/<id>",
            "GET /borrowers/<id>/repayments"
        ]
    })


@app.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    if not username or not password:
        return jsonify({"error": "Username and password are required."}), 400

    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password))
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        return jsonify({"error": "Username already exists."}), 409

    conn.close()
    return jsonify({"message": f"User '{username}' registered successfully."}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    password = data.get("password") or ""

    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    conn.close()

    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid username or password."}), 401

    token = secrets.token_hex(24)
    ACTIVE_TOKENS[token] = username
    return jsonify({"message": "Login successful.", "token": token}), 200


@app.route("/borrowers/<int:borrower_id>", methods=["GET"])
@login_required
def get_borrower(borrower_id):
    conn = get_db()
    borrower = conn.execute("SELECT * FROM borrowers WHERE id = ?", (borrower_id,)).fetchone()
    conn.close()

    if not borrower:
        return jsonify({"error": "Borrower not found."}), 404

    return jsonify(dict(borrower)), 200


@app.route("/borrowers/<int:borrower_id>/repayments", methods=["GET"])
@login_required
def get_repayments(borrower_id):
    conn = get_db()
    borrower = conn.execute("SELECT id, full_name FROM borrowers WHERE id = ?", (borrower_id,)).fetchone()
    if not borrower:
        conn.close()
        return jsonify({"error": "Borrower not found."}), 404

    rows = conn.execute(
        "SELECT id, borrower_id, amount_paid, payment_date, status FROM repayments WHERE borrower_id = ?",
        (borrower_id,)
    ).fetchall()
    conn.close()

    return jsonify({
        "borrower_id": borrower["id"],
        "borrower_name": borrower["full_name"],
        "repayments": [dict(r) for r in rows]
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True)
