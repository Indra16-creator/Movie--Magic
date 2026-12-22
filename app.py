"""
Movie Magic - Smart Movie Ticket Booking System
Optional Python Flask + SQLite REST Backend.

NOTE: The web app also works 100% standalone when you double-click `index.html`
in Chrome (zero installation required). When you run `python app.py`, the exact
same frontend automatically detects `/api/health` and persists bookings & users
inside a local SQLite database (`movie_magic.db`).
"""

import json
import os
import re
import sqlite3
from datetime import datetime, timedelta
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from werkzeug.security import check_password_hash, generate_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "movie_magic.db"
SAMPLE_DATA_PATH = BASE_DIR / "data" / "sample_movies.json"

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Creates SQLite tables and seeds demo bookings on first run."""
    with get_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                phone TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                booking_id TEXT PRIMARY KEY,
                movie_id TEXT NOT NULL,
                movie_title TEXT NOT NULL,
                poster TEXT,
                certificate TEXT,
                language TEXT,
                format TEXT,
                theatre_id TEXT NOT NULL,
                theatre_name TEXT NOT NULL,
                screen TEXT,
                show_date TEXT NOT NULL,
                show_time TEXT NOT NULL,
                seats_json TEXT NOT NULL,
                seat_details_json TEXT,
                combo_id TEXT,
                combo_name TEXT,
                combo_price REAL DEFAULT 0,
                promo_code TEXT,
                ticket_subtotal REAL DEFAULT 0,
                discount REAL DEFAULT 0,
                convenience_fee REAL DEFAULT 0,
                gst REAL DEFAULT 0,
                total_amount REAL NOT NULL,
                customer_name TEXT NOT NULL,
                customer_email TEXT NOT NULL,
                customer_phone TEXT NOT NULL,
                customer_age INTEGER,
                payment_method TEXT,
                payment_status TEXT,
                status TEXT NOT NULL DEFAULT 'Confirmed',
                created_at TEXT NOT NULL
            )
            """
        )

        # Seed sample bookings if table is empty
        count = conn.execute("SELECT COUNT(*) FROM bookings").fetchone()[0]
        if count == 0:
            today = datetime.now()
            demo_rows = [
                (
                    "MM-DEMO-8492K1",
                    "eclipse-protocol",
                    "Eclipse Protocol",
                    "assets/posters/eclipse-protocol.jpg",
                    "UA 16+",
                    "English",
                    "IMAX 3D",
                    "imax-grand",
                    "Movie Magic Grand IMAX",
                    "Screen 1 - IMAX Laser",
                    (today + timedelta(days=1)).strftime("%Y-%m-%d"),
                    "08:00 PM",
                    json.dumps(["D5", "D6"]),
                    json.dumps(
                        [
                            {"id": "D5", "tier": "Royal Prime", "price": 280},
                            {"id": "D6", "tier": "Royal Prime", "price": 280},
                        ]
                    ),
                    "duo",
                    "Royal Duo Combo",
                    340,
                    "MAGIC10",
                    560,
                    56,
                    50,
                    9,
                    903,
                    "Aarav Sharma",
                    "aarav.sharma@college.edu",
                    "9876543210",
                    21,
                    "UPI",
                    "PAID (DEMO)",
                    "Confirmed",
                    (today - timedelta(hours=18)).isoformat(),
                ),
                (
                    "MM-DEMO-5721R8",
                    "shadow-verdict",
                    "Shadow Verdict",
                    "assets/posters/shadow-verdict.jpg",
                    "UA 16+",
                    "Tamil",
                    "Dolby Atmos",
                    "royal-velvet",
                    "Royal Velvet Multiplex",
                    "Audi 3 - 4K HDR",
                    (today + timedelta(days=2)).strftime("%Y-%m-%d"),
                    "05:30 PM",
                    json.dumps(["B4", "B5"]),
                    json.dumps(
                        [
                            {"id": "B4", "tier": "VIP Gold Recliner", "price": 420},
                            {"id": "B5", "tier": "VIP Gold Recliner", "price": 420},
                        ]
                    ),
                    "solo",
                    "Solo Popcorn & Soda",
                    190,
                    "",
                    840,
                    0,
                    50,
                    9,
                    1089,
                    "Priya Nair",
                    "priya.nair@college.edu",
                    "9123456789",
                    20,
                    "Credit / Debit Card",
                    "PAID (DEMO)",
                    "Confirmed",
                    (today - timedelta(hours=44)).isoformat(),
                ),
            ]
            conn.executemany(
                """
                INSERT INTO bookings VALUES (
                    ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
                )
                """,
                demo_rows,
            )
        conn.commit()


def row_to_booking(row):
    return {
        "bookingId": row["booking_id"],
        "movieId": row["movie_id"],
        "movieTitle": row["movie_title"],
        "poster": row["poster"],
        "certificate": row["certificate"],
        "language": row["language"],
        "format": row["format"],
        "theatreId": row["theatre_id"],
        "theatreName": row["theatre_name"],
        "screen": row["screen"],
        "date": row["show_date"],
        "time": row["show_time"],
        "seats": json.loads(row["seats_json"] or "[]"),
        "seatDetails": json.loads(row["seat_details_json"] or "[]"),
        "comboId": row["combo_id"],
        "comboName": row["combo_name"],
        "comboPrice": row["combo_price"],
        "promoCode": row["promo_code"],
        "ticketSubtotal": row["ticket_subtotal"],
        "discount": row["discount"],
        "convenienceFee": row["convenience_fee"],
        "gst": row["gst"],
        "totalAmount": row["total_amount"],
        "customerName": row["customer_name"],
        "customerEmail": row["customer_email"],
        "customerPhone": row["customer_phone"],
        "customerAge": row["customer_age"],
        "paymentMethod": row["payment_method"],
        "paymentStatus": row["payment_status"],
        "status": row["status"],
        "createdAt": row["created_at"],
    }


def valid_email(email: str) -> bool:
    return bool(re.match(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$", email or ""))


def valid_phone(phone: str) -> bool:
    return bool(re.match(r"^[6-9]\d{9}$", phone or ""))


# ----------------------- FRONTEND ROUTES -----------------------
@app.route("/")
def serve_home():
    return send_from_directory(BASE_DIR, "index.html")


# ----------------------- REST API ROUTES -----------------------
@app.get("/api/health")
def api_health():
    return jsonify({"status": "ok", "app": "Movie Magic", "backend": "Flask + SQLite"})


@app.get("/api/movies")
def api_movies():
    if SAMPLE_DATA_PATH.exists():
        with open(SAMPLE_DATA_PATH, "r", encoding="utf-8") as f:
            return jsonify(json.load(f))
    return jsonify({"movies": []})


@app.get("/api/bookings")
def api_get_bookings():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM bookings ORDER BY created_at DESC"
        ).fetchall()
    return jsonify({"bookings": [row_to_booking(r) for r in rows]})


@app.post("/api/bookings")
def api_create_booking():
    payload = request.get_json(silent=True) or {}

    required = ["bookingId", "movieId", "movieTitle", "theatreId", "date", "time", "seats", "customerName", "customerEmail", "customerPhone"]
    missing = [k for k in required if not payload.get(k)]
    if missing:
        return jsonify({"error": f"Missing required fields: {', '.join(missing)}"}), 400

    if not valid_email(payload.get("customerEmail", "")):
        return jsonify({"error": "Invalid customer email address."}), 400
    if not valid_phone(payload.get("customerPhone", "")):
        return jsonify({"error": "Invalid 10-digit mobile number."}), 400
    if not isinstance(payload.get("seats"), list) or not (1 <= len(payload["seats"]) <= 10):
        return jsonify({"error": "Select between 1 and 10 seats."}), 400

    with get_db() as conn:
        # Prevent double booking of the same seat
        existing = conn.execute(
            """
            SELECT seats_json FROM bookings
            WHERE status = 'Confirmed' AND movie_id = ? AND theatre_id = ? AND show_date = ? AND show_time = ?
            """,
            (payload["movieId"], payload["theatreId"], payload["date"], payload["time"]),
        ).fetchall()
        occupied = set()
        for row in existing:
            occupied.update(json.loads(row["seats_json"] or "[]"))

        conflicts = [s for s in payload["seats"] if s in occupied]
        if conflicts:
            return jsonify({"error": f"Seats already booked: {', '.join(conflicts)}"}), 409

        conn.execute(
            """
            INSERT INTO bookings VALUES (
                ?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
            )
            """,
            (
                payload["bookingId"],
                payload["movieId"],
                payload["movieTitle"],
                payload.get("poster", ""),
                payload.get("certificate", ""),
                payload.get("language", ""),
                payload.get("format", ""),
                payload["theatreId"],
                payload.get("theatreName", ""),
                payload.get("screen", ""),
                payload["date"],
                payload["time"],
                json.dumps(payload["seats"]),
                json.dumps(payload.get("seatDetails", [])),
                payload.get("comboId", "none"),
                payload.get("comboName", ""),
                float(payload.get("comboPrice", 0)),
                payload.get("promoCode", ""),
                float(payload.get("ticketSubtotal", 0)),
                float(payload.get("discount", 0)),
                float(payload.get("convenienceFee", 0)),
                float(payload.get("gst", 0)),
                float(payload.get("totalAmount", 0)),
                payload["customerName"].strip(),
                payload["customerEmail"].strip().lower(),
                payload["customerPhone"].strip(),
                payload.get("customerAge"),
                payload.get("paymentMethod", "UPI"),
                payload.get("paymentStatus", "PAID (DEMO)"),
                "Confirmed",
                payload.get("createdAt") or datetime.now().isoformat(),
            ),
        )
        conn.commit()

    return jsonify({"message": "Booking saved successfully.", "bookingId": payload["bookingId"]}), 201


@app.post("/api/bookings/<booking_id>/cancel")
def api_cancel_booking(booking_id):
    with get_db() as conn:
        cur = conn.execute(
            "UPDATE bookings SET status = 'Cancelled' WHERE booking_id = ?",
            (booking_id,),
        )
        conn.commit()
        if cur.rowcount == 0:
            return jsonify({"error": "Booking ID not found."}), 404
    return jsonify({"message": "Booking cancelled.", "bookingId": booking_id})


@app.post("/api/register")
def api_register():
    data = request.get_json(silent=True) or {}
    name = (data.get("name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    phone = (data.get("phone") or "").strip()
    password = data.get("password") or ""

    if len(name) < 3:
        return jsonify({"error": "Name must be at least 3 characters."}), 400
    if not valid_email(email):
        return jsonify({"error": "Invalid email address."}), 400
    if not valid_phone(phone):
        return jsonify({"error": "Invalid 10-digit mobile number."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400

    pw_hash = generate_password_hash(password)
    try:
        with get_db() as conn:
            conn.execute(
                "INSERT INTO users (name, email, phone, password_hash, created_at) VALUES (?,?,?,?,?)",
                (name, email, phone, pw_hash, datetime.now().isoformat()),
            )
            conn.commit()
    except sqlite3.IntegrityError:
        return jsonify({"error": "This email is already registered."}), 409

    return jsonify(
        {
            "user": {
                "name": name,
                "email": email,
                "phone": phone,
                "memberSince": datetime.now().isoformat(),
            }
        }
    ), 201


@app.post("/api/login")
def api_login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    with get_db() as conn:
        user = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify({"error": "Invalid email or password."}), 401

    return jsonify(
        {
            "user": {
                "name": user["name"],
                "email": user["email"],
                "phone": user["phone"],
                "memberSince": user["created_at"],
            }
        }
    )


@app.errorhandler(404)
def not_found(_):
    return jsonify({"error": "Resource not found."}), 404


@app.errorhandler(500)
def server_error(_):
    return jsonify({"error": "Internal server error. Please try again."}), 500


if __name__ == "__main__":
    init_db()
    port = int(os.environ.get("PORT", 5000))
    print(f"\n🎬 Movie Magic is running at http://127.0.0.1:{port}\n")
    app.run(debug=False, host="127.0.0.1", port=port)
