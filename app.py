
import os
import mysql.connector
from flask import Flask, jsonify

app = Flask(__name__)

# Create a connection to the MySQL server
def get_server_connection():
    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        port=int(os.environ.get("DB_PORT", 3306)),
        user=os.environ.get("DB_USERNAME"),
        password=os.environ.get("DB_PASSWORD"),
        connection_timeout=10
    )


# Create the database if it does not exist
def create_database():
    connection = None
    cursor = None

    try:
        connection = get_server_connection()
        cursor = connection.cursor()

        cursor.execute(
            "CREATE DATABASE IF NOT EXISTS studentdb"
        )

        app.logger.info("Database studentdb is ready.")

    finally:
        if cursor:
            cursor.close()
        if connection:
            connection.close()


# Connect to the studentdb database
def get_db_connection():
    create_database()

    return mysql.connector.connect(
        host=os.environ.get("DB_HOST"),
        port=int(os.environ.get("DB_PORT", 3306)),
        database=os.environ.get("DB_NAME", "studentdb"),
        user=os.environ.get("DB_USERNAME"),
        password=os.environ.get("DB_PASSWORD"),
        connection_timeout=10
    )


# Home route
@app.route('/')
def home():
    return "Welcome to Student Management Application!"


# Application health check
@app.route('/health')
def health():
    return jsonify({
        "status": "Application is running"
    })


# Database health check
@app.route('/db-health')
def db_health():
    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        cursor.execute("SELECT 1")
        result = cursor.fetchone()

        return jsonify({
            "status": "Database connected successfully",
            "test_result": result[0]
        })

    except Exception:
        app.logger.exception("Database health check failed")

        return jsonify({
            "status": "Database connection failed",
            "error": "Check application logs for details"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


# Retrieve student records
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

        cursor.execute(
            "SELECT id, name, course FROM students"
        )

        students = cursor.fetchall()

        return jsonify(students)

    except Exception:
        app.logger.exception("Could not retrieve student records")

        return jsonify({
            "error": "Unable to retrieve student records"
        }), 500

    finally:
        if cursor:
            cursor.close()
        if connection and connection.is_connected():
            connection.close()


if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000
    )
