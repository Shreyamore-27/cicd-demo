import os
import mysql.connector
from flask import Flask, jsonify

app = Flask(__name__)

def get_db_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        port=int(os.environ.get("DB_PORT", 3306)),
        database=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USERNAME"),
        password=os.environ.get("DB_PASSWORD"),
        connection_timeout=10
    )


@app.route('/')
def home():
    return "Welcome to Student Management Application!"


@app.route('/health')
def health():
    return jsonify({"status": "Application is running"})


@app.route('/db-health')
def db_health():
    try:
        connection = get_db_connection()
        cursor = connection.cursor()
        cursor.execute("SELECT 1")
        result = cursor.fetchone()

        cursor.close()
        connection.close()

        return jsonify({
            "status": "Database connected successfully",
            "test_result": result[0]
        })

    except Exception as error:
        app.logger.exception("Database health check failed")
        return jsonify({
            "status": "Database connection failed",
            "error": str(error)
        }), 500


@app.route('/students')
def get_students():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                course VARCHAR(100) NOT NULL
            )
        """)

        cursor.execute("SELECT COUNT(*) AS total FROM students")
        if cursor.fetchone()["total"] == 0:
            cursor.executemany(
                "INSERT INTO students (name, course) VALUES (%s, %s)",
                [
                    ("Shreya", "Data Science"),
                    ("Rahul", "Computer Engineering"),
                    ("Priya", "Information Technology")
                ]
            )
            connection.commit()

        cursor.execute("SELECT id, name, course FROM students")
        students = cursor.fetchall()

        return jsonify(students)

    except Exception:
        app.logger.exception("Could not retrieve students from MySQL")
        return jsonify({"error": "Unable to retrieve student records"}), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
