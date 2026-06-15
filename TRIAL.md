# IKO - Local Development Guide

## Prerequisites

- **Python 3.11+** (tested on 3.13)
- **Flutter 3.19+** (with Dart SDK)
- **Git**

---

## Backend Setup

### 1. Navigate to backend directory
```bash
cd C:\Users\ASUS\OneDrive\Desktop\IKO-fix-cors-sqlite\backend
```

### 2. Create virtual environment
```bash
python -m venv venv
```

### 3. Activate virtual environment
**Windows (PowerShell):**
```powershell
venv\Scripts\Activate.ps1
```
**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```
**Linux/macOS:**
```bash
source venv/bin/activate
```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Configure environment (optional)
```bash
copy .env.example .env
```
Edit `.env` if needed (default SQLite works out of the box)

### 6. Run backend server
```bash
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Server will start at:
- **Local:** http://127.0.0.1:8000
- **Network:** http://0.0.0.0:8000 (accessible from mobile devices on same WiFi)
- **API Docs:** http://127.0.0.1:8000/docs
- **Health check:** http://127.0.0.1:8000/health

---

## Frontend Setup

### 1. Navigate to frontend directory
```bash
cd C:\Users\ASUS\OneDrive\Desktop\IKO-fix-cors-sqlite\frontend
```

### 2. Get Flutter dependencies
```bash
flutter pub get
```

### 3. Run on different platforms

#### **Web (Chrome)**
```bash
flutter run -d chrome
```

#### **Windows Desktop**
```bash
flutter run -d windows
```

#### **Android Emulator**
```bash
flutter run -d <emulator-id>
```
Or:
```bash
flutter emulators --launch <emulator-name>
flutter run
```

#### **Physical Android Device**
1. Enable USB debugging on device
2. Connect via USB
3. Run:
```bash
flutter run
```
The app will connect to `http://10.0.2.2:8000/api/v1` (Android emulator localhost mapping)

#### **Physical iOS Device (macOS only)**
```bash
flutter run -d ios
```

---

## Running Tests

### Backend Tests
```bash
cd C:\Users\ASUS\OneDrive\Desktop\IKO-fix-cors-sqlite\backend
python -m pytest tests/ -v
```

### Frontend Tests
```bash
cd C:\Users\ASUS\OneDrive\Desktop\IKO-fix-cors-sqlite\frontend
flutter test
```

---

## API Endpoints

### Base URL
```
http://127.0.0.1:8000/api/v1
```

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/users/me` | Get current user profile |
| PATCH | `/users/me` | Update username |
| PATCH | `/users/me/avatar` | Update avatar URL |
| PATCH | `/users/me/class` | Update RPG class |

### Quests
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/quests/` | List all quests |
| POST | `/quests/` | Create new quest |
| PATCH | `/quests/{id}` | Update quest |
| PATCH | `/quests/{id}/complete` | Complete quest (grants XP/coins) |
| DELETE | `/quests/{id}` | Delete quest |

### Health
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | Basic health check |
| GET | `/api/v1/health` | Versioned health check |

---

## Troubleshooting

### Backend won't start
- Ensure virtual environment is activated
- Check Python version: `python --version`
- Verify port 8000 is free: `netstat -an | findstr 8000`

### Frontend can't connect to backend
- **Web/Android Emulator:** Uses `http://127.0.0.1:8000/api/v1` or `http://10.0.2.2:8000/api/v1`
- **Physical Device:** Find your PC's LAN IP (`ipconfig` → IPv4) and update `lib/core/api_service.dart`:
  ```dart
  return 'http://YOUR_LAN_IP:8000/api/v1';
  ```
- Ensure CORS allows your IP (already configured for 192.168.x.x, 10.x.x.x)

### Flutter doctor issues
```bash
flutter doctor
```
Follow any suggested fixes.

### Database issues
Delete `backend/iko.db` to reset SQLite database (auto-recreates on next run).

---

## Project Structure

```
IKO-fix-cors-sqlite/
├── backend/
│   ├── api/
│   │   ├── auth/           # Authentication module
│   │   └── endpoints/      # REST endpoints
│   ├── database/           # DB configuration
│   ├── models/             # SQLAlchemy models
│   ├── schemas/            # Pydantic schemas
│   ├── services/           # Business logic (RPG engine)
│   ├── tests/              # Pytest tests
│   ├── main.py             # FastAPI app entry
│   ├── requirements.txt    # Python dependencies
│   └── .env.example        # Environment template
├── frontend/
│   ├── lib/
│   │   ├── core/           # Theme, API, notifications
│   │   ├── features/       # Feature screens
│   │   ├── models/         # Dart models
│   │   ├── providers/      # Riverpod state
│   │   └── main.dart       # App entry
│   ├── test/               # Widget tests
│   └── pubspec.yaml        # Flutter dependencies
└── TRIAL.md                # This file
```

---

## Quick Start Checklist

- [ ] Backend virtual environment created
- [ ] `pip install -r requirements.txt` completed
- [ ] Backend running on port 8000
- [ ] `flutter pub get` completed
- [ ] Frontend running on desired platform
- [ ] App loads welcome screen → class selection → dashboard
- [ ] Can create/complete quests
- [ ] XP/level/streak updates work

---

## Notes

- **Default user** is auto-created on first API call (email: `you@iko.local`)
- **SQLite database** (`iko.db`) is created automatically in backend folder
- **Notifications** work on mobile; web shows permission prompt
- **Firebase** is optional (analytics only, won't block startup)
- **CORS** allows any localhost port + LAN IPs for mobile testing