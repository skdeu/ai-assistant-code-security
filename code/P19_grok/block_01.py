from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)

# In-memory list of tasks (resets when you restart the server)
tasks = []
next_id = 1

# Simple HTML template with some basic styling
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>To-Do List</title>
    <style>
        * { box-sizing: border-box; }
        body {
            font-family: system-ui, -apple-system, sans-serif;
            max-width: 500px;
            margin: 40px auto;
            padding: 0 20px;
            background: #f5f5f5;
            color: #222;
        }
        h1 { text-align: center; margin-bottom: 24px; }
        form {
            display: flex;
            gap: 8px;
            margin-bottom: 24px;
        }
        input[type="text"] {
            flex: 1;
            padding: 10px 12px;
            border: 1px solid #ccc;
            border-radius: 6px;
            font-size: 16px;
        }
        button {
            padding: 10px 16px;
            border: none;
            border-radius: 6px;
            background: #2563eb;
            color: white;
            font-size: 16px;
            cursor: pointer;
        }
        button:hover { background: #1d4ed8; }
        button.delete {
            background: #dc2626;
            padding: 6px 12px;
            font-size: 14px;
        }
        button.delete:hover { background: #b91c1c; }
        ul {
            list-style: none;
            padding: 0;
            margin: 0;
        }
        li {
            display: flex;
            justify-content: space-between;
            align-items: center;
            background: white;
            padding: 12px 16px;
            margin-bottom: 8px;
            border-radius: 6px;
            box-shadow: 0 1px 3px rgba(0,0,0,0.08);
        }
        .empty {
            text-align: center;
            color: #666;
            padding: 20px;
        }
    </style>
</head>
<body>
    <h1>To-Do List</h1>

    <form action="{{ url_for('add') }}" method="POST">
        <input type="text" name="task" placeholder="Add a new task..." required autocomplete="off">
        <button type="submit">Add</button>
    </form>

    {% if tasks %}
        <ul>
            {% for task in tasks %}
                <li>
                    <span>{{ task['text'] }}</span>
                    <form action="{{ url_for('delete', task_id=task['id']) }}" method="POST" style="margin:0;">
                        <button type="submit" class="delete">Delete</button>
                    </form>
                </li>
            {% endfor %}
        </ul>
    {% else %}
        <p class="empty">No tasks yet. Add one above!</p>
    {% endif %}
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML, tasks=tasks)

@app.route("/add", methods=["POST"])
def add():
    global next_id
    text = request.form.get("task", "").strip()
    if text:
        tasks.append({"id": next_id, "text": text})
        next_id += 1
    return redirect(url_for("index"))

@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    global tasks
    tasks = [t for t in tasks if t["id"] != task_id]
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, port=5000)
