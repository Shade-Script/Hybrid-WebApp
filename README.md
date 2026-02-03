# Chemical Equipment Parameter Visualizer

A hybrid Web and Desktop application for analyzing chemical equipment data.

## Features
- **Backend:** Django + Django REST Framework.
- **Web App:** React (Vite) + TailwindCSS + Chart.js.
- **Desktop App:** PyQt5 + Matplotlib.
- **Authentication:** Basic Auth secured API (Login required for all apps).
- **PDF Reporting:** Generate and download PDF summaries of equipment data.
- **Modern UI:** Dark theme, sidebar navigation, and responsive design across platforms.

## Credentials
The application is secured by default. Use the following credentials to log in:
- **Username:** `admin`
- **Password:** `password123`

---

## Setup Instructions

### Prerequisites
- Python 3.10+
- Node.js & npm

### 1. Backend (Django)
```bash
cd backend
# Create virtual env (if not exists)
python -m venv venv 
# Activate venv
# Windows:
..\venv\Scripts\activate
# Linux/Mac: source ../venv/bin/activate

# Install dependencies
pip install django djangorestframework django-cors-headers pandas reportlab

# Migrations
python manage.py makemigrations
python manage.py migrate

# Initialize Admin User (Run this if you don't have the db.sqlite3 file)
# echo "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@example.com', 'password123')" | python manage.py shell

# Run Server
python manage.py runserver
```
API runs at `http://localhost:8000`.

### 2. Web Frontend
```bash
cd web
npm install
npm run dev
```
Web App runs at `http://localhost:5173`.
*Authentication required on load.*

### 3. Desktop App
Ensure the backend is running.
```bash
cd desktop
# Activate project venv
..\venv\Scripts\activate

# Install dependencies
pip install pyqt5 matplotlib requests

# Run App
python main.py
```
*Login dialog will appear on startup.*

---

## Usage Guide
1.  **Login** using the credentials above.
2.  **Upload** a CSV file (use `sample_equipment_data.csv` provided in the root directory).
3.  **Dashboard:** View key metrics (Total Equipment, Averages) and the Distribution Chart.
4.  **Charts:** The bar chart visualizes equipment counts by type.
5.  **History:** Access previously uploaded datasets.
6.  **PDF Report:** Click "Export PDF" (Desktop) or "Download PDF" (Web) to save a summary report.
