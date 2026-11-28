
from flask import Flask, request, jsonify
from werkzeug.exceptions import BadRequest
from decimal import Decimal, InvalidOperation
from defusedxml import ElementTree as ET

app = Flask(__name__)

# Maximum upload size: 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024


@app.route("/api/orders", methods=["POST"])
def get_orders():
    """
    Accept an XML file containing orders and return
    a JSON list of order IDs and totals.
    """

    # Validate uploaded file
    if "file" not in request.files:
        return jsonify({
            "error": "Missing XML file. Upload using field name 'file'."
        }), 400

    uploaded_file = request.files["file"]

    if not uploaded_file.filename:
        return jsonify({
            "error": "No file selected."
        }), 400

    # Read and parse XML safely
    try:
        xml_data = uploaded_file.read()

        if not xml_data:
            return jsonify({
                "error": "Uploaded XML file is empty."
            }), 400

        root = ET.fromstring(xml_data)

    except ET.ParseError:
        return jsonify({
            "error": "Invalid XML format."
        }), 400

    except Exception:
        return jsonify({
            "error": "Unable to process uploaded XML file."
        }), 400

    orders = []

    # Extract order IDs and totals
    for order in root.findall(".//order"):
        order_id = order.get("id")
        total_element = order.find("total")

        if not order_id:
            return jsonify({
                "error": "An order is missing its ID."
            }), 400

        if total_element is None or total_element.text is None:
            return jsonify({
                "error": f"Order {order_id} is missing its total."
            }), 400

        try:
            total = Decimal(total_element.text.strip())

            if not total.is_finite() or total < 0:
                raise InvalidOperation

        except (InvalidOperation, ValueError):
            return jsonify({
                "error": f"Invalid total for order {order_id}."
            }), 400

        orders.append({
            "order_id": order_id,
            "total": float(total)
        })

    if not orders:
        return jsonify({
            "error": "No orders found in XML file."
        }), 400

    return jsonify({
        "count": len(orders),
        "orders": orders
    }), 200


@app.errorhandler(413)
def file_too_large(error):
    return jsonify({
        "error": "Uploaded file exceeds the 10 MB limit."
    }), 413


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )
