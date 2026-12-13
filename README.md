# NoteTask: A Cloud-Based Student Organizer

ITCL204, Applied Project | Faris Abdullah Al-Fuwairis | Supervisor: Dr. Ali Al-Kuraidis

NoteTask is a bilingual (Arabic/English) web app that organizes subjects, assignments, notes, and exams, shows smart deadline alerts, and extracts text from photos using OCR.

## Links

- GitHub: https://github.com/fariswwwefm/Notetask
- Live app (AWS EC2): http://3.88.171.231:8501 (the IP changes when the lab restarts)

## Tech Stack

Python, Streamlit, PostgreSQL 16, Docker, Docker Compose, Tesseract OCR (Arabic + English), AWS EC2.

## Run Locally

1. Install Docker Desktop.
2. Copy `.env.example` to `.env` and set a password.
3. Run:

```bash
docker compose up -d --build
```

4. Open http://localhost:8501

## Deploy on AWS EC2

1. Launch an Ubuntu 24.04 instance and open ports 22 and 8501 in the Security Group.
2. Install Docker:

```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose-v2 git
sudo systemctl enable --now docker
```

3. Clone the repository:

```bash
git clone https://github.com/fariswwwefm/Notetask.git
cd Notetask
```

4. Create `.env` from `.env.example` and set a strong password.
5. Start the system:

```bash
docker compose up -d --build
```

## Reliability

- `restart: always` on both containers
- PostgreSQL healthcheck; the app starts only when the database is healthy
- Docker Volume `db_data` keeps data across restarts
- The database port is not exposed to the internet

## Project Structure

```
app/            Streamlit app (app.py, db.py, ocr.py)
diagrams/       ERD and architecture diagram
screenshots/    Evidence screenshots
report/         Project report
Dockerfile, docker-compose.yml, init.sql, requirements.txt, .env.example
```