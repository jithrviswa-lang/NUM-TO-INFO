import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# ===== CHANGE YOUR API KEY HERE =====
DEFAULT_API_KEY = "viswa"   # <-- Edit this to your desired secret key
# =====================================

# Use environment variable if available (for Vercel deployment), otherwise use the default above
API_KEY = os.environ.get("API_KEY", DEFAULT_API_KEY)

# Field mapping from upstream API to your desired output
FIELD_MAPPING = {
    'name': 'NAME',
    'father_name': 'FATHER/HUSBAND',
    'mobile': 'MOBILE',
    'alt_mobile': 'ALTERNATE MOBILE',
    'circle': 'CIRCLE',
    'email': 'EMAIL',
    'address': 'ADDRESS',
    'aadhar': 'AADHAAR'
}

@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def catch_all(path):
    if not path.startswith('num='):
        return jsonify({"error": "Use /num=PHONE_NUMBER?key=YOUR_KEY"}), 400

    phone_number = path[4:]

    if not phone_number:
        return jsonify({"error": "Missing phone number. Example: /num=1234567890"}), 400

    key = request.args.get('key')

    if not key or key != API_KEY:
        return jsonify({"error": "Invalid or missing API key. Pass ?key=YOUR_KEY"}), 403

    # Use the new API
    upstream_url = f"https://viswajeethu.hiteckgroup.workers.dev/?mobile={phone_number}"
    try:
        resp = requests.get(upstream_url)
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.RequestException:
        return jsonify({"error": "Upstream API unreachable"}), 502
    except ValueError:
        return jsonify({"error": "Invalid JSON from upstream"}), 502

    # Extract the results list - adjust based on actual response structure
    if isinstance(data, dict) and data.get("results"):
        entries = data["results"]
    elif isinstance(data, list):
        entries = data
    else:
        return jsonify({"error": "Unexpected upstream response format"}), 502

    results = []
    for item in entries:
        if isinstance(item, dict):
            filtered = {}
            for upstream_field, output_field in FIELD_MAPPING.items():
                if upstream_field in item:
                    filtered[output_field] = item[upstream_field]
            if filtered:  # Only add if we got at least one field
                results.append(filtered)

    # If no results found, return empty array with credit lines
    if not results:
        results = []

    # Append credit lines
    results.append("Telegram:@viswajeethu")
    results.append("APIs channel: https://t.me/viswa_apis")
    results.append("APIs channel2: https://t.me/viswaxabhi")

    return jsonify(results), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)