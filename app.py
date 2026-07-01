import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

# ===== CHANGE YOUR API KEY HERE =====
DEFAULT_API_KEY = "viswa"   # <-- Edit this to your desired secret key
# =====================================

# Use environment variable if available (for Vercel deployment), otherwise use the default above
API_KEY = os.environ.get("API_KEY", DEFAULT_API_KEY)

REQUIRED_FIELDS = ['NAME', 'fname', 'ADDRESS', 'circle', 'MOBILE', 'alt', 'id']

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

    upstream_url = f"https://rough-cloud-0ea6.ruhatrahmani.workers.dev/?query={phone_number}"
    try:
        resp = requests.get(upstream_url)
        resp.raise_for_status()
        data = resp.json()
    except requests.exceptions.RequestException:
        return jsonify({"error": "Upstream API unreachable"}), 502
    except ValueError:
        return jsonify({"error": "Invalid JSON from upstream"}), 502

    # Extract the results list from the nested structure
    if isinstance(data, dict) and data.get("result", {}).get("results"):
        entries = data["result"]["results"]
    elif isinstance(data, list):
        entries = data
    else:
        return jsonify({"error": "Unexpected upstream response format"}), 502

    results = []
    for item in entries:
        if isinstance(item, dict) and 'NAME' in item:
            filtered = {field: item.get(field) for field in REQUIRED_FIELDS if field in item}
            results.append(filtered)

    # Append credit lines (these become strings in the JSON array)
    results.append("Telegram:@viswajeethu")
    results.append("APIs channel: https://t.me/viswa_apis")
    results.append("APIs channel2: https://t.me/viswaxabhi")

    return jsonify(results), 200

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)