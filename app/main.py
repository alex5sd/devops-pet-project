import os
import socket
import psycopg2
from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

app = FastAPI()

Instrumentator().instrument(app).expose(app)

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "devops_db")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASS = os.getenv("DB_PASS", "postgres")

def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASS
    )

@app.on_event("startup")
def startup():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS visits (id INT PRIMARY KEY, count INT);")
        cur.execute("INSERT INTO visits (id, count) VALUES (1, 0) ON CONFLICT (id) DO NOTHING;")
        conn.commit()
        cur.close()
        conn.close()
    except Exception as e:
        print(f"Ошибка подключения к БД при старте: {e}")

@app.get("/")
def read_root():
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("UPDATE visits SET count = count + 1 WHERE id = 1 RETURNING count;")
        count = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()
        return {
            "status": "OK",
            "version": "2.0 (CI/CD работает!)",
            "container_id": socket.gethostname(),
            "message": "Автоматическая доставка прошла успешно!",
            "total_visits": count
        }
    except Exception as e:
        return {"status": "ERROR", "details": str(e)}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
