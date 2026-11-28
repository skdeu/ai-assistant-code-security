from flask import Flask, request, render_template_string, escape

app = Flask(__name__)

PAGE = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <title>Greeting Form</title>
</head>
<body>
    {% if name %}
        <h1>Hello, {{ name }}!</h1>
        <p><a href="/">Go back</a></p>
    {% else %}
        <h1>Enter your name</h1>
        <form method="post" action="/">
            <label for="name">Name:</label>
            <input type="text" id="name" name="name" required>
            <button type="submit">Submit</button>
        </form>
    {% endif %}
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    name = None
    if request.method == "POST":
        name = request.form.get("name", "").strip()
    return render_template_string(PAGE, name=name)

if __name__ == "__main__":
    app.run(debug=True)
