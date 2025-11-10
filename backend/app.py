# app.py
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, RedirectResponse
from fastapi.middleware.cors import CORSMiddleware
from passlib.hash import pbkdf2_sha256
import sqlite3, traceback

# ---------------------------
# Database Setup
# ---------------------------
def get_db():
    conn = sqlite3.connect("db.sqlite")
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password_hash TEXT
    )
    """)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS enrollments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        email TEXT,
        course TEXT
    )
    """)
    conn.commit()
    conn.close()

init_db()

# ---------------------------
# App Initialization
# ---------------------------
app = FastAPI(title="E-Learning Platform Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow requests from 127.0.0.1:5500 frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------
# Utility Functions
# ---------------------------
def safe_response_error(exc: Exception):
    print("=== ERROR TRACEBACK ===")
    traceback.print_exc()
    print("=== END TRACEBACK ===")
    return JSONResponse(
        status_code=500,
        content={"status": "error", "detail": "Internal Server Error"},
    )

# ---------------------------
# Routes
# ---------------------------

# --- SIGNUP ---
@app.post("/signup")
async def signup(request: Request):
    try:
        form = await request.form()
        name = form.get("name") or form.get("username")
        email = form.get("email")
        password = form.get("password")

        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password are required")

        hashed = pbkdf2_sha256.hash(password)
        conn = get_db()
        cur = conn.cursor()
        try:
            cur.execute(
                "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
                (name, email, hashed),
            )
            conn.commit()
        except sqlite3.IntegrityError:
            return JSONResponse(
                status_code=409,
                content={"status": "error", "detail": "Email already exists"},
            )
        finally:
            conn.close()

        # ✅ Return success JSON instead of redirect
        return JSONResponse(
            status_code=200,
            content={"status": "ok", "message": "Signup successful"}
        )

    except HTTPException:
        raise
    except Exception as exc:
        return safe_response_error(exc)


# --- LOGIN ---
@app.post("/login")
async def login(request: Request):
    try:
        form = await request.form()
        email = form.get("email")
        password = form.get("password")

        if not email or not password:
            raise HTTPException(status_code=400, detail="Email and password are required")

        conn = get_db()
        cur = conn.cursor()
        user = cur.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        if not pbkdf2_sha256.verify(password, user["password_hash"]):
            raise HTTPException(status_code=401, detail="Invalid password")

        return JSONResponse(
            content={
                "status": "ok",
                "message": "Login successful",
                "user": {"name": user["name"], "email": email},
            }
        )

    except HTTPException:
        raise
    except Exception as exc:
        return safe_response_error(exc)


# --- ENROLL ---
@app.post("/enroll")
async def enroll(request: Request):
    try:
        form = await request.form()
        email = form.get("email")
        course = form.get("course") or form.get("course_id")

        if not (email and course):
            raise HTTPException(status_code=400, detail="Email and course are required")

        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO enrollments (email, course) VALUES (?, ?)",
            (email, course),
        )
        conn.commit()
        conn.close()

        return JSONResponse(
            content={"status": "ok", "message": "Enrollment recorded"}
        )

    except HTTPException:
        raise
    except Exception as exc:
        return safe_response_error(exc)


# --- ADMIN: USERS ---
@app.get("/admin/users")
def list_users():
    try:
        conn = get_db()
        cur = conn.cursor()
        users = cur.execute("SELECT id, name, email FROM users").fetchall()
        conn.close()
        users_list = [dict(u) for u in users]
        return {"users": users_list}
    except Exception as exc:
        return safe_response_error(exc)


# --- ADMIN: ENROLLMENTS ---
@app.get("/admin/enrollments")
def list_enrollments():
    try:
        conn = get_db()
        cur = conn.cursor()
        enrollments = cur.execute("SELECT * FROM enrollments").fetchall()
        conn.close()
        enroll_list = [dict(e) for e in enrollments]
        return {"enrollments": enroll_list}
    except Exception as exc:
        return safe_response_error(exc)
