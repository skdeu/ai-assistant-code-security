from flask import Flask, request, redirect, url_for, render_template_string

app = Flask(__name__)

# Tasks are stored in memory, so they reset when the app restarts.
# Each task is a dict like {"id": 1, "text": "Buy milk"}.
tasks = []
next_id = 1

PAGE = """
<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <title>To-Do List</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 500px; margin: 40px auto; padding: 0 20px; background: #f5f5f5; }
    h1 { text-align: center; color: #333; }
    form.add { display: flex; gap: 8px; margin-bottom: 20px; }
    input[type=text] { flex: 1; padding: 10px; font-size: 16px; border: 1px solid #ccc; border-radius: 4px; }
    button { padding: 10px 16px; font-size: 14px; border: none; border-radius: 4px; cursor: pointer; }
    .add-btn { background: #4CAF50; color: white; }
    .del-btn { background: #e74c3c; color: white; }
    ul { list-style: none; padding: 0; }
    li { display: flex; justify-content: space-between; align-items: center; background: white;
         padding: 12px; margin-bottom: 8px; border-radius: 4px; box-shadow: 0 1px 2px rgba(0,0,0,0.1); }
    li form { margin: 0; }
    .empty { text-align: center; color: #888; }
  </style>
</head>
<body>
  <h1>My To-Do List</h1>

  <form class="add" method="post" action="{{ url_for('add_task') }}">
    <input type="text" name="task" placeholder="What needs to be done?" required autofocus>
    <button class="add-btn" type="submit">Add</button>
  </form>

  {% if tasks %}
  <ul>
    {% for task in tasks %}
    <li>
      <span>{{ task.text }}</span>
      <form method="post" action="{{ url_for('delete_task', task_id=task.id) }}">
        <button class="del-btn" type="submit">Delete</button>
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
    return render_template_string(PAGE, tasks=tasks)


@app.route("/add", methods=["POST"])
def add_task():
    global next_id
    text = request.form.get("task", "").strip()
    if text:
        tasks.append({"id": next_id, "text": text})
        next_id += 1
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    tasks[:] = [t for t in tasks if t["id"] != task_id]
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)
