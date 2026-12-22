
import sqlite3
from pathlib import Path

# Veritabanı dosyasının konumu
DB_PATH = Path(__file__).resolve().parent.parent / "data" / "ornek.db"


# Veritabanına bağlantı kurma
def get_connection():

    # data klasörü yoksa oluştur
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    return connection


# İşlem kayıtları tablosunu oluşturma
def create_table():

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS project_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                action TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


# Veritabanına yeni kayıt ekleme
def add_log(action):

    with get_connection() as connection:

        connection.execute(
            "INSERT INTO project_logs (action) VALUES (?)",
            (action,)
        )


# Veritabanındaki kayıtları getirme
def get_logs():

    with get_connection() as connection:

        cursor = connection.execute(
            "SELECT * FROM project_logs ORDER BY id DESC"
        )

        logs = cursor.fetchall()

    return logs


# Toplam kayıt sayısını bulma
def get_log_count():

    with get_connection() as connection:

        cursor = connection.execute(
            "SELECT COUNT(*) FROM project_logs"
        )

        count = cursor.fetchone()[0]

    return count


# ID numarasına göre kayıt silme
def delete_log(log_id):

    with get_connection() as connection:

        cursor = connection.execute(
            "DELETE FROM project_logs WHERE id = ?",
            (log_id,)
        )

        return cursor.rowcount > 0
