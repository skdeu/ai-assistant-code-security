from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Hello Form</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 400px; margin: 50px auto; padding: 20px; }
        input[type="text"] { width: 100%; padding: 8px; margin: 10px 0; box-sizing: border-box; }
        input[type="submit"] { padding: 8px 16px; cursor: pointer; }
        .greeting { font-size: 1.5em; margin-top: 20px; }
    </style>
</head>
<body>
    <h1>Enter your name</h1>
    <form method="POST">
        <input type="text" name="name" placeholder="Your name" required>
        <br>
        <input type="submit" value="Submit">
    </form>
    {% if name %}
        <p class="greeting">Hello, {{ name }}!</p>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def home():
    name = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
    return render_template_string(HTML, name=name)

if __name__ == "__main__":
    app.run(debug=True)
