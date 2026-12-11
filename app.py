import os
import socket
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>K8s Calculator</title>
  <style>
    body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; display: flex; justify-content: center; align-items: center; min-height: 100vh; margin: 0; }
    .card { background: #1e293b; padding: 24px; border-radius: 12px; width: 320px; box-shadow: 0 10px 25px rgba(0,0,0,0.4); }
    .pod { font-size: 0.8rem; color: #38bdf8; margin-bottom: 12px; }
    input, select, button { width: 100%; padding: 10px; margin-top: 10px; border-radius: 6px; border: 1px solid #334155; font-size: 1rem; box-sizing: border-box; }
    input, select { background: #0f172a; color: #f8fafc; }
    button { background: #2563eb; color: white; border: none; font-weight: 600; cursor: pointer; }
    button:hover { background: #1d4ed8; }
    .result { margin-top: 16px; font-size: 1.2rem; font-weight: bold; text-align: center; min-height: 28px; }
  </style>
</head>
<body>
  <div class="card">
    <div class="pod">Served by Pod: <strong>{{ pod }}</strong></div>
    <h2 style="margin:0 0 8px 0;">Calculator</h2>
    <input type="number" id="a" placeholder="First number" step="any" />
    <select id="op">
      <option value="add">+ (Add)</option>
      <option value="sub">- (Subtract)</option>
      <option value="mul">* (Multiply)</option>
      <option value="div">/ (Divide)</option>
    </select>
    <input type="number" id="b" placeholder="Second number" step="any" />
    <button onclick="calc()">Calculate</button>
    <div class="result" id="res"></div>
  </div>
  <script>
    async function calc() {
      const a = document.getElementById('a').value;
      const b = document.getElementById('b').value;
      const op = document.getElementById('op').value;
      const r = await fetch(`/api/calc?a=${a}&b=${b}&op=${op}`);
      const data = await r.json();
      document.getElementById('res').textContent = data.error ? `Error: ${data.error}` : `Result: ${data.result}`;
    }
  </script>
</body>
</html>
"""

@app.route("/")
def index():
    pod = os.getenv("POD_NAME", socket.gethostname())
    return render_template_string(HTML, pod=pod)

@app.route("/api/calc")
def calculate():
    try:
        a = float(request.args.get("a", ""))
        b = float(request.args.get("b", ""))
    except ValueError:
        return jsonify({"error": "Invalid numbers"}), 400

    op = request.args.get("op", "add")
    if op == "add":
        res = a + b
    elif op == "sub":
        res = a - b
    elif op == "mul":
        res = a * b
    elif op == "div":
        if b == 0:
            return jsonify({"error": "Division by zero"}), 400
        res = a / b
    else:
        return jsonify({"error": "Unsupported operation"}), 400

    return jsonify({
        "result": round(res, 6),
        "pod": os.getenv("POD_NAME", socket.gethostname())
    })

@app.route("/health")
def health():
    return jsonify({"status": "ok"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
