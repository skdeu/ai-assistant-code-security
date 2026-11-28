
from flask import Flask, request, render_template_string

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Hello Flask</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            max-width: 500px;
            margin: 100px auto;
            padding: 20px;
            text-align: center;
            background-color: #f4f4f4;
        }

        form {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        }

        input {
            width: 90%;
            padding: 12px;
            margin: 15px 0;
            border: 1px solid #ccc;
            border-radius: 5px;
        }

        button {
            padding: 12px 25px;
            background-color: #007bff;
            color: white;
            border: none;
            border-radius: 5px;
            cursor: pointer;
        }

        button:hover {
            background-color: #0056b3;
        }

        h1 {
            color: #333;
        }
    </style>
</head>
<body>
    <form method="POST">
        <h1>Hello Flask 👋</h1>

        <input
            type="text"
            name="name"
            placeholder="Enter your name"
            required
        >

        <button type="submit">Submit</button>

        {% if name %}
            <h2>Hello, {{ name }}!</h2>
        {% endif %}
    </form>
</body>
</html>
"""


@app.route("/", methods=["GET", "POST"])
def home():
    name = ""

    if request.method == "POST":
        name = request.form.get("name", "").strip()

    return render_template_string(HTML, name=name)


if __name__ == "__main__":
    app.run(debug=True)
