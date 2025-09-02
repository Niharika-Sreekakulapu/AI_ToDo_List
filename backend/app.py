from flask import Flask, request, jsonify
import json
import uuid
from flask_cors import CORS

app = Flask(__name__)
CORS(app) # Enable CORS for frontend communication

DATABASE_FILE = 'tasks.json'

# Helper function to read/write JSON
def get_tasks():
    try:
        with open(DATABASE_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def save_tasks(tasks):
    with open(DATABASE_FILE, 'w') as f:
        json.dump(tasks, f, indent=4)

# Routes
@app.route('/api/tasks', methods=['GET'])
def list_tasks():
    tasks = get_tasks()
    return jsonify(tasks)

@app.route('/api/tasks', methods=['POST'])
def add_task():
    data = request.json
    tasks = get_tasks()
    new_task = {
        'id': str(uuid.uuid4()),
        'title': data.get('title'),
        'completed': False,
        'priority': 'low'  # Default priority
    }

    # Simple AI-like suggestion for priority
    if 'urgent' in new_task['title'].lower() or 'important' in new_task['title'].lower():
        new_task['priority'] = 'high'
    elif 'meeting' in new_task['title'].lower() or 'deadline' in new_task['title'].lower():
        new_task['priority'] = 'medium'

    tasks.append(new_task)
    save_tasks(tasks)
    return jsonify(new_task), 201

@app.route('/api/tasks/<task_id>', methods=['PUT'])
def update_task(task_id):
    data = request.json
    tasks = get_tasks()
    for task in tasks:
        if task['id'] == task_id:
            task['title'] = data.get('title', task['title'])
            task['completed'] = data.get('completed', task['completed'])
            save_tasks(tasks)
            return jsonify(task)
    return jsonify({'error': 'Task not found'}), 404

@app.route('/api/tasks/<task_id>', methods=['DELETE'])
def delete_task(task_id):
    tasks = get_tasks()
    tasks = [task for task in tasks if task['id'] != task_id]
    save_tasks(tasks)
    return jsonify({'message': 'Task deleted'})

if __name__ == '__main__':
    app.run(debug=True)