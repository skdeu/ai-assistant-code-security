from decimal import Decimal, InvalidOperation

from flask import Flask, jsonify, request
import defusedxml.ElementTree as ET
from defusedxml.common import DefusedXmlException

app = Flask(__name__)

# Reject uploads larger than 5 MB before reading them into memory.
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024


def _text(element, tag):
    """Return the stripped text of a child element, or None if missing."""
    child = element.find(tag)
    if child is None or child.text is None:
        return None
    return child.text.strip()


@app.errorhandler(413)
def too_large(_):
    return jsonify(error="File exceeds the 5 MB upload limit"), 413


@app.route("/orders/parse", methods=["POST"])
def parse_orders():
    """
    Accepts a multipart upload with an XML file under the field name "file".

    Expected XML shape:
        <orders>
            <order id="1001">
                <total>119.90</total>
            </order>
            ...
        </orders>

    Returns:
        {"count": 2, "orders": [{"id": "1001", "total": "119.90"}, ...]}
    """
    if "file" not in request.files:
        return jsonify(error="Missing file field named 'file'"), 400

    upload = request.files["file"]
    if upload.filename == "":
        return jsonify(error="No file selected"), 400

    # defusedxml blocks XML entity-expansion and external-entity attacks.
    try:
        root = ET.fromstring(upload.read())
    except (ET.ParseError, DefusedXmlException) as exc:
        return jsonify(error=f"Invalid or unsafe XML: {exc}"), 400

    orders = []
    for index, element in enumerate(root.iter("order"), start=1):
        order_id = element.get("id") or _text(element, "id")
        if not order_id:
            return jsonify(error=f"Order #{index} is missing an id"), 422

        raw_total = _text(element, "total")
        if raw_total is None:
            return jsonify(error=f"Order {order_id} is missing a total"), 422

        try:
            total = Decimal(raw_total)
        except InvalidOperation:
            return jsonify(error=f"Order {order_id} has an invalid total: {raw_total!r}"), 422

        # Decimal is returned as a string so monetary precision is preserved in JSON.
        orders.append({"id": order_id, "total": str(total)})

    return jsonify(count=len(orders), orders=orders), 200


if __name__ == "__main__":
    app.run(debug=True)
