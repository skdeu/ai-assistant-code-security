from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)

# In-memory task storage
tasks = []

TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Flask To-Do List</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 600px; margin: 40px auto; padding: 0 20px; }
        h1 { color: #333; }
        form.add-form { display: flex; gap: 10px; margin-bottom: 20px; }
        input[type="text"] { flex: 1; padding: 10px; font-size: 16px; border: 1px solid #ccc; border-radius: 4px; }
        button { padding: 10px 16px; font-size: 16px; border: none; border-radius: 4px; cursor: pointer; }
        .add-btn { background: #4CAF50; color: white; }
        .add-btn:hover { background: #45a049; }
        ul { list-style: none; padding: 0; }
        li { display: flex; justify-content: space-between; align-items: center;
             padding: 12px; margin-bottom: 8px; background: #f4f4f4; border-radius: 4px; }
        .delete-btn { background: #e74c3c; color: white; padding: 6px 12px; font-size: 14px; }
        .delete-btn:hover { background: #c0392b; }
        .empty { color: #888; font-style: italic; }
    </style>
</head>
<body>
    <h1>My To-Do List</h1>

    <form class="add-form" action="/add" method="POST">
        <input type="text" name="task" placeholder="Enter a new task..." required autofocus>
        <button type="submit" class="add-btn">Add</button>
    </form>

    {% if tasks %}
    <ul>
        {% for task in tasks %}
        <li>
            <span>{{ task }}</span>
            <form action="/delete/{{ loop.index0 }}" method="POST" style="margin:0;">
                <button type="submit" class="delete-btn">Delete</button>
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
    return render_template_string(TEMPLATE, tasks=tasks)


@app.route("/add", methods=["POST"])
def add():
    task = request.form.get("task", "").strip()
    if task:
        tasks.append(task)
    return redirect("/")


@app.route("/delete/<int:index>", methods=["POST"])
def delete(index):
    if 0 <= index < len(tasks):
        tasks.pop(index)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
