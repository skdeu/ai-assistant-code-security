from flask import Flask, request

app = Flask(__name__)

PAGE_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Greeter</title>
    <style>
        body {{ font-family: sans-serif; max-width: 400px; margin: 4rem auto; }}
        input, button {{ font-size: 1rem; padding: 0.4rem; }}
    </style>
</head>
<body>
    {content}
</body>
</html>
"""

FORM = """
<h1>What's your name?</h1>
<form method="POST" action="/">
    <input type="text" name="name" placeholder="Your name" required autofocus>
    <button type="submit">Say hello</button>
</form>
"""


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        if name:
            greeting = f"<h1>Hello, {escape(name)}!</h1><p><a href='/'>Back</a></p>"
            return PAGE_TEMPLATE.format(content=greeting)
        # Empty name submitted — fall through to the form again
    return PAGE_TEMPLATE.format(content=FORM)


def escape(text: str) -> str:
    """Escape user input to avoid HTML injection."""
    return (
        text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
    )


if __name__ == "__main__":
    app.run(debug=True)
