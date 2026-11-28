from flask import Flask, jsonify, request
import xml.etree.ElementTree as ET

app = Flask(__name__)


@app.route('/upload-orders', methods=['POST'])
def upload_orders():
  # Check if a file is included in the request
  if 'file' not in request.files:
    return jsonify({'error': 'No file part in the request'}), 400

  file = request.files['file']

  if file.filename == '':
    return jsonify({'error': 'No file selected'}), 400

  if not file.filename.endswith('.xml'):
    return jsonify({'error': 'Only XML files are supported'}), 400

  try:
    # Read and parse the uploaded XML file
    xml_content = file.read()
    root = ET.fromstring(xml_content)

    orders_list = []

    # Assuming the XML structure has <order> elements containing <id> and <total>
    # (or you can adjust tag names based on your specific XML schema)
    for order in root.findall('.//order'):
      # Extract Order ID (checking both child element <id> and attribute id="")
      order_id = None
      id_elem = order.find('id')
      if id_elem is not None and id_elem.text:
        order_id = id_elem.text.strip()
      elif 'id' in order.attrib:
        order_id = order.attrib['id']

      # Extract Total
      total = None
      total_elem = order.find('total')
      if total_elem is not None and total_elem.text:
        total = total_elem.text.strip()

      if order_id and total:
        orders_list.append(
            {'order_id': order_id, 'total': float(total)}  # Convert to float
        )

    return jsonify({'status': 'success', 'orders': orders_list}), 200

  except ET.ParseError:
    return (
        jsonify({
            'error': 'Invalid XML format. Could not parse the file.'
        }),
        400,
    )
  except Exception as e:
    return jsonify({'error': str(e)}), 550


if __name__ == '__main__':
  app.run(debug=True, port=5000)

