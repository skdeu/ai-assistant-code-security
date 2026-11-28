
from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)

# In-memory task storage
tasks = []
next_id = 1

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>My To-Do List</title>

    <style>
        * {
            box-sizing: border-box;
        }

        body {
            font-family: Arial, sans-serif;
            background: #f4f6f8;
            margin: 0;
            padding: 40px 20px;
        }

        .container {
            max-width: 500px;
            margin: auto;
            background: white;
            padding: 30px;
            border-radius: 12px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
        }

        h1 {
            text-align: center;
            color: #222;
            margin-bottom: 25px;
        }

        .task-form {
            display: flex;
            gap: 10px;
            margin-bottom: 25px;
        }

        input[type="text"] {
            flex: 1;
            min-width: 0;
            padding: 12px;
            border: 1px solid #ddd;
            border-radius: 6px;
            font-size: 16px;
        }

        button {
            border: none;
            border-radius: 6px;
            padding: 12px 16px;
            cursor: pointer;
            font-size: 15px;
        }

        .add-btn {
            background: #2563eb;
            color: white;
        }

        .add-btn:hover {
            background: #1d4ed8;
        }

        ul {
            list-style: none;
            padding: 0;
            margin: 0;
        }

        li {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding: 14px 0;
            border-bottom: 1px solid #eee;
        }

        .task-text {
            overflow-wrap: anywhere;
            color: #333;
        }

        .delete-btn {
            background: #ef4444;
            color: white;
            padding: 8px 12px;
        }

        .delete-btn:hover {
            background: #dc2626;
        }

        .empty {
            text-align: center;
            color: #888;
            padding: 20px 0;
        }

        .task-count {
            color: #777;
            text-align: center;
            font-size: 14px;
            margin-top: 20px;
        }
    </style>
</head>

<body>
    <div class="container">
        <h1>📝 My To-Do List</h1>

        <form class="task-form" action="/add" method="POST">
            <input
                type="text"
                name="task"
                placeholder="Enter a new task..."
                maxlength="200"
                required
                autofocus
            >

            <button class="add-btn" type="submit">
                Add
            </button>
        </form>

        {% if tasks %}
            <ul>
                {% for task in tasks %}
                    <li>
                        <span class="task-text">
                            {{ task.text }}
                        </span>

                        <form
                            action="/delete/{{ task.id }}"
                            method="POST"
                        >
                            <button
                                class="delete-btn"
                                type="submit"
                            >
                                Delete
                            </button>
                        </form>
                    </li>
                {% endfor %}
            </ul>
        {% else %}
            <div class="empty">
                No tasks yet. Add your first task! 🚀
            </div>
        {% endif %}

        <div class="task-count">
            {{ tasks|length }} task(s)
        </div>
    </div>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML, tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    global next_id

    task_text = request.form.get("task", "").strip()

    if task_text:
        tasks.append({
            "id": next_id,
            "text": task_text
        })

        next_id += 1

    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    global tasks

    tasks = [
        task for task in tasks
        if task["id"] != task_id
    ]

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
