# Mental Health Full Stack

A full-stack mood logging module using Django and React.

## Backend (Django)

### Setup

1. Copy `.env.example` to `.env`.
2. Install backend dependencies:

```powershell
cd "C:\Users\acer\OneDrive\Desktop\mental health\backend"
python -m pip install -r requirements.txt
```

3. Configure MySQL in `.env` if you want to use MySQL. If not, the app will use local SQLite.

### Run

```powershell
cd "C:\Users\acer\OneDrive\Desktop\mental health\backend"
python manage.py migrate
python manage.py runserver
```

API will be available at `http://127.0.0.1:8000/api/`.

## Frontend (React + Vite)

### Setup

```powershell
cd "C:\Users\acer\OneDrive\Desktop\mental health\frontend"
npm install
```

### Run

```powershell
cd "C:\Users\acer\OneDrive\Desktop\mental health\frontend"
npm run dev
```

Access the frontend at `http://localhost:3000`.

## API Endpoints

- `POST /api/log-mood/`
- `GET /api/insights/`

## Notes

- The React app sends mood data to the Django API.
- The Django backend stores moods in MySQL if configured, otherwise SQLite.
