from flask import Flask, request, jsonify, render_template, send_file
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

app = Flask(__name__)

# --- Global Data ---
data = {
    "months": ["Jan 2025", "Feb 2025", "Mar 2025"],
    "monthly_revenue": [200000, 220000, 210000],
    "monthly_expenses": [110000, 110000, 110000],
    "cash_balance": [1090000, 1200000, 1300000],
    "credits": 100,
    "scenarios_run": 0,
    "reports_generated": 0
}

@app.route('/')
def index():
    return render_template('index.html', data=data)

# ---- Pathway Update ----
@app.route('/pathway', methods=['POST'])
def pathway():
    payload = request.json
    action = payload.get('action')
    amount = float(payload.get('amount', 0))

    if action == "Increase revenue":
        data["monthly_revenue"] = [r + amount for r in data["monthly_revenue"]]
    elif action in ["Add new expense", "Add irregular expense"]:
        data["monthly_expenses"] = [e + amount for e in data["monthly_expenses"]]

    # Update cash balance after changes
    data["cash_balance"] = [
        rev - exp for rev, exp in zip(data["monthly_revenue"], data["monthly_expenses"])
    ]

    return jsonify({
        "message": f"{action} applied by ₹{amount}",
        "months": data["months"],
        "monthly_revenue": data["monthly_revenue"],
        "monthly_expenses": data["monthly_expenses"],
        "cash_balance": data["cash_balance"]
    })

# ---- Scenario Simulation ----
@app.route('/simulate', methods=['POST'])
def simulate():
    payload = request.json
    engineers = int(payload.get("engineers", 0))
    marketing = float(payload.get("marketing", 0))
    price_change = float(payload.get("price_change", 0))

    # Apply scenario
    new_expenses = [e + engineers*40000 + marketing for e in data["monthly_expenses"]]
    new_revenue = [r * (1 + price_change/100) for r in data["monthly_revenue"]]
    new_cash = [rev - exp for rev, exp in zip(new_revenue, new_expenses)]

    data["scenarios_run"] += 1

    return jsonify({
        "new_revenue": new_revenue,
        "new_expenses": new_expenses,
        "new_cash": new_cash,
        "engineers": engineers,
        "marketing": marketing,
        "price_change": price_change
    })

# ---- Status ----
@app.route('/status', methods=['GET'])
def status():
    return jsonify({
        "credits": data["credits"],
        "scenarios_run": data["scenarios_run"],
        "reports_generated": data["reports_generated"]
    })

# ---- Export PDF ----
@app.route('/export-pdf', methods=['GET'])
def export_pdf():
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    c.setFont("Helvetica-Bold", 16)
    c.drawString(180, 750, "CFO Helper — Budget Report")

    c.setFont("Helvetica", 12)
    c.drawString(50, 700, f"Months: {data['months']}")
    c.drawString(50, 680, f"Revenue: {data['monthly_revenue']}")
    c.drawString(50, 660, f"Expenses: {data['monthly_expenses']}")
    c.drawString(50, 640, f"Cash Balance: {data['cash_balance']}")
    c.drawString(50, 620, f"Credits Left: {data['credits']}")
    c.drawString(50, 600, f"Scenarios Run: {data['scenarios_run']}")
    c.drawString(50, 580, f"Reports Generated: {data['reports_generated']}")

    c.showPage()
    c.save()
    buffer.seek(0)

    data["reports_generated"] += 1

    return send_file(buffer, as_attachment=True,
                     download_name="budget_report.pdf",
                     mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)
