from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import inspect, text

from database.database import engine, Base
from api.endpoints import quests, users

# Initialize database tables
Base.metadata.create_all(bind=engine)


def ensure_last_active_date_column():
    """Ensure the `last_active_date` column exists on the `users` table for SQLite DBs.
    This runs a safe ALTER TABLE to add the column when it's missing (nullable DateTime).
    """
    try:
        inspector = inspect(engine)
        if "users" in inspector.get_table_names():
            cols = [c["name"] for c in inspector.get_columns("users")]
            if "last_active_date" not in cols:
                with engine.connect() as conn:
                    conn.execute(text("ALTER TABLE users ADD COLUMN last_active_date DATETIME"))
                    # commit for some engines; with connection context this is safe
    except Exception:
        # If anything goes wrong here we don't want to crash the app on startup.
        # Migration can be retried manually later.
        pass


# Run lightweight migration / schema fix
ensure_last_active_date_column()

app = FastAPI(
    title="IKO API",
    description="Backend API for IKO Gamified Life Operating System",
    version="1.0.0"
)

# Configure CORS - Allow localhost, LAN IPs for mobile testing, and common dev origins
origins = [
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:3000",
    "http://127.0.0.1",
    "http://127.0.0.1:8080",
    "http://127.0.0.1:3000",
    "http://10.0.2.2",  # Android emulator
    "http://10.0.2.2:8000",
    "http://10.0.2.2:3000",
]

# Allow any localhost origin (any port) for development using a regex.
# Allow LAN IPs (192.168.x.x, 10.x.x.x, 172.16-31.x.x) for mobile device testing
lan_regex = r"^http://(localhost|127\.0\.0\.1|10\.\d+\.\d+\.\d+|192\.168\.\d+\.\d+|172\.(1[6-9]|2\d|3[0-1])\.\d+\.\d+)(:\d+)?$"

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=lan_regex,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers with API versioning
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(quests.router, prefix="/api/v1/quests", tags=["quests"])

@app.get("/")
def read_root():
    return {"message": "Welcome to IKO API"}

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/api/v1/health")
def api_health_check():
    return {"status": "ok", "version": "v1"}

