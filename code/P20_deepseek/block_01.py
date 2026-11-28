from flask import Flask, request, jsonify
import xml.etree.ElementTree as ET

app = Flask(__name__)


def parse_orders(xml_bytes):
    """Parse XML bytes and return list of {order_id, total} dicts."""
    root = ET.fromstring(xml_bytes)
    orders = []

    # Adjust the path below to match your XML structure.
    # This assumes: <orders><order id="..."><item price=".." qty=".."/>...</order></orders>
    for order in root.findall(".//order"):
        order_id = order.get("id") or order.findtext("id") or order.findtext("order_id")
        if order_id is None:
            continue

        total = 0.0
        for item in order.findall(".//item"):
            price = item.get("price") or item.findtext("price") or 0
            qty = item.get("qty") or item.findtext("qty") or item.findtext("quantity") or 1
            try:
                total += float(price) * float(qty)
            except (TypeError, ValueError):
                continue

        orders.append({"order_id": order_id, "total": round(total, 2)})

    return orders


@app.route("/orders", methods=["POST"])
def upload_orders():
    if "file" not in request.files:
        return jsonify({"error": "No file part 'file' in request"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    try:
        xml_bytes = file.read()
        orders = parse_orders(xml_bytes)
    except ET.ParseError as e:
        return jsonify({"error": f"Invalid XML: {e}"}), 400
    except Exception as e:
        return jsonify({"error": str(e)}), 500

    return jsonify({"orders": orders, "count": len(orders)}), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
