
from flask import Flask, jsonify

app = Flask(__name__)

students = [
    {"id": 1, "name": "Shreya", "course": "Data Science"},
    {"id": 2, "name": "Rahul", "course": "Computer Engineering"},
    {"id": 3, "name": "Priya", "course": "Information Technology"}
]

@app.route('/')
def home():
    return "Welcome to Student Management Application!"

@app.route('/students')
def get_students():
    return jsonify(students)

@app.route('/health')
def health():
    return jsonify({"status": "Application is running"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
