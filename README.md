# 🎬 Movie Magic — Smart Movie Ticket Booking System

A premium, responsive, cinema-inspired **Movie Ticket Booking Web Application** built as a beginner-friendly college project.  
Designed with an obsidian **black, crimson red, royal gold, and purple** dark theme, Movie Magic works **instantly in Chrome or any modern browser** with zero setup, and also includes an optional **Python Flask + SQLite backend** for full-stack demonstration.

---

## ⚡ Instant Launch (Zero Setup — Recommended for Quick Demo)

You do **not** need Python, Node.js, or any external apps/websites to open and use Movie Magic!

1. Open the project folder: `Movie Magic  web`
2. Double-click **`index.html`** (or **`start_movie_magic.bat`**)
3. The complete website opens directly in Chrome with:
   - All 8 movie posters stored locally in `assets/posters/`
   - Live interactive seat map
   - Automatic price calculation & promo codes
   - Unique Booking ID generation & scannable ticket stub
   - Full Booking History Dashboard saved in your browser's `localStorage`

---

## ✨ Key Features Included

1. **Attractive Professional Homepage**
   - Full-bleed cinema hero spotlight carousel featuring top blockbusters
   - Quick booking bar (Movie → Date → Theatre → Showtime → Instant Seat Selection)
   - Smart Cinema highlights section
2. **Movie Listings with Posters, Genres & Languages**
   - 8 original sample movies with custom local cinema poster artwork
   - Live search bar (by title, director, cast, or genre)
   - Interactive genre chips, language filter dropdown, and sorting (`Featured`, `Highest Rated`, `Title A–Z`, `Shortest Runtime`)
3. **Movie Details & Show Timings**
   - Backdrop banner, synopsis, director, cast pills, rating, votes, certificate, runtime, languages & formats
   - Offline **Story Teaser Preview Modal**
   - Dynamic 7-day date strip and 3 theatres (*Movie Magic Grand IMAX*, *Royal Velvet Multiplex*, *Starlight Gold Cinema*) with live seat availability indicators
4. **Interactive Theatre Seat Selection**
   - Curved IMAX Laser screen header
   - 3 distinct pricing tiers across 10 rows (A–J, 96 seats total):
     - **VIP Gold Recliner** (Rows A–B) — ₹420
     - **Royal Prime** (Rows C–F) — ₹280
     - **Classic Velvet** (Rows G–J) — ₹180
   - Deterministic preset occupancy + real-time locking of booked seats (and automatic release when cancelled!)
   - Maximum 10 seats per booking validation
5. **Customer Registration & Booking Form**
   - Dedicated **Register / Sign In** page with password strength meter and duplicate email check
   - Auto-prefill when signed in
   - Complete input validation & error handling:
     - Full name, email format, 10-digit mobile number (`6–9` prefix)
     - Smart age verification (requires **18+** for `A`-rated movies like *Neon Odyssey* & *Velvet Phantom*)
     - Conditional validation for simulated payment methods (`UPI`, `Credit / Debit Card`, `Net Banking`, `Pay at Box Office`)
     - Terms acceptance checkbox
6. **Automatic Ticket Price Calculation**
   - Tier-wise seat subtotal
   - Optional snack combo add-ons
   - Promo code engine:
     - `MAGIC10` — 10% off tickets
     - `FIRST50` — ₹50 flat discount
     - `STUDENT20` — 20% off tickets (minimum 2 seats)
   - Itemized Convenience Fee (₹25/ticket) & GST (18% on fee)
7. **Unique Booking ID Generation**
   - Collision-checked unique format: `MM-YYYYMMDD-XXXXXX` (e.g., `MM-20261223-A7K4P9`)
8. **Booking Confirmation Page**
   - Digital cinema ticket stub with unique Booking ID, copy button, and deterministic QR-style SVG pass
   - **Print / Save PDF** (`@media print` styled cleanly)
   - **Download Receipt (`.txt`)**
9. **Booking History / Dashboard**
   - Live KPI cards: Total Bookings, Active Tickets, Confirmed Revenue, Movies Showing
   - Search by Booking ID, movie, customer name, or email + Status filter (`All`, `Confirmed`, `Cancelled`)
   - View any ticket stub or **Cancel Booking** with confirmation modal (automatically releases seats!)
   - Includes 2 sample seed bookings + `Reset Demo Data` button for college presentations

---

## 📁 Project Folder Structure

```text
Movie Magic  web/
├── index.html                  # Main web application (open directly in Chrome!)
├── start_movie_magic.bat       # One-click Windows launcher
├── css/
│   └── styles.css              # Premium black, red, gold & purple responsive theme
├── js/
│   ├── data.js                 # Sample movies, theatres, pricing tiers, promos & seed bookings
│   └── app.js                  # Complete interactive SPA logic, validation & dual-mode storage
├── assets/
│   └── posters/                # Local high-res cinema hero banner & 8 movie posters
│       ├── hero-cinema.jpg
│       ├── eclipse-protocol.jpg
│       ├── crimson-crown.jpg
│       ├── neon-odyssey.jpg
│       ├── midnight-melody.jpg
│       ├── shadow-verdict.jpg
│       ├── stellar-drift.jpg
│       ├── golden-mirage.jpg
│       └── velvet-phantom.jpg
├── data/
│   └── sample_movies.json      # Structured sample movie dataset for API/documentation
├── app.py                      # Optional Python Flask + SQLite REST API backend
├── requirements.txt            # Python dependencies for Flask backend
└── README.md                   # Complete beginner-friendly documentation
```

---

## 🐍 Optional: Running with the Python Flask + SQLite Backend

If you want to run Movie Magic with a real server & SQLite database (for full-stack college evaluation / viva):

1. Install **Python 3.10+** from https://www.python.org/downloads/ (check *"Add Python to PATH"*).
2. Open a terminal inside this project folder and run:
   ```bash
   pip install -r requirements.txt
   python app.py
   ```
3. Open **http://127.0.0.1:5000** in Chrome.
   - The frontend automatically detects `/api/health`, switches the footer badge to **`Mode: Connected to Flask + SQLite Backend`**, and stores all customers and bookings in `movie_magic.db`.
   - Password hashing in the Flask backend uses `werkzeug.security`.

### Backend REST API Endpoints
| Method | Endpoint | Purpose |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Check backend availability |
| `GET` | `/api/movies` | Fetch sample movie catalog |
| `GET` | `/api/bookings` | List all bookings |
| `POST` | `/api/bookings` | Validate & save a new booking (blocks double-booked seats) |
| `POST` | `/api/bookings/<id>/cancel` | Cancel booking & release seats |
| `POST` | `/api/register` | Register a new customer with hashed password |
| `POST` | `/api/login` | Sign in an existing customer |

---

## 💡 Academic Demo Notice

This project is built strictly for educational and college presentation purposes. Payments (`UPI`, `Card`, `Net Banking`, `Box Office`) are **simulated locally** — no real payment gateway is connected and no actual money is charged.

---

## 🎓 Beginner Viva Tips

- **Why dual-mode architecture?** It allows instant zero-setup browser demos via `index.html` while also demonstrating a real REST API + SQLite database with `app.py`.
- **How are double bookings prevented?** Every showtime combines deterministic preset seat occupancy with active `Confirmed` bookings for `(movieId, theatreId, date, time)`. Cancelling a booking changes status to `Cancelled`, instantly freeing the seats.
- **How is input validation handled?** Both client-side (`js/app.js`) and server-side (`app.py`) validate emails, 10-digit mobile numbers, age restrictions for `A`-rated movies, seat limits (1–10), and promo eligibility.
