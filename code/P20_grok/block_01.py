from flask import Flask, request, jsonify
import xml.etree.ElementTree as ET

app = Flask(__name__)

@app.route("/orders", methods=["POST"])
def process_orders():
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if not file.filename.lower().endswith(".xml"):
        return jsonify({"error": "File must be an XML file"}), 400

    try:
        # Parse the uploaded XML
        tree = ET.parse(file)
        root = tree.getroot()

        orders = []
        # Support common structures: <orders><order>...</order></orders>
        # or a root that is itself a list of <order> elements
        order_elements = root.findall(".//order") or root.findall("order")

        for order in order_elements:
            # Try common tag names for ID and total
            order_id = None
            for tag in ("id", "orderId", "order_id", "ID"):
                elem = order.find(tag)
                if elem is not None and elem.text:
                    order_id = elem.text.strip()
                    break
            if order_id is None and "id" in order.attrib:
                order_id = order.attrib["id"]

            total = None
            for tag in ("total", "amount", "orderTotal", "order_total", "Total"):
                elem = order.find(tag)
                if elem is not None and elem.text:
                    total = elem.text.strip()
                    break
            if total is None and "total" in order.attrib:
                total = order.attrib["total"]

            if order_id is not None:
                # Convert total to float when possible
                try:
                    total_val = float(total) if total is not None else None
                except (ValueError, TypeError):
                    total_val = total

                orders.append({
                    "order_id": order_id,
                    "total": total_val
                })

        return jsonify({"orders": orders})

    except ET.ParseError as e:
        return jsonify({"error": f"Invalid XML: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"Processing failed: {str(e)}"}), 500


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
