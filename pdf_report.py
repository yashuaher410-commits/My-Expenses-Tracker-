from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from io import BytesIO


def generate_pdf(transactions, month):

    buffer = BytesIO()

    pdf = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()

    elements = []

    elements.append(Paragraph("My Expense Tracker Report", styles["Title"]))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph("Month: " + month, styles["Heading2"]))
    elements.append(Spacer(1, 15))

    income = sum(float(t["amount"]) for t in transactions if t["category"] == "Income")
    expense = sum(float(t["amount"]) for t in transactions if t["category"] == "Expense")
    balance = income - expense

    elements.append(Paragraph(f"Total Income: Rs. {income:.2f}", styles["Normal"]))
    elements.append(Paragraph(f"Total Expense: Rs. {expense:.2f}", styles["Normal"]))
    elements.append(Paragraph(f"Balance: Rs. {balance:.2f}", styles["Normal"]))

    elements.append(Spacer(1, 20))

    data = [["Description", "Amount", "Category"]]

    for t in transactions:
        data.append([
            t["description"],
            str(t["amount"]),
            t["category"]
        ])

    table = Table(data)

    table.setStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.pink),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 1, colors.grey),
        ("PADDING", (0, 0), (-1, -1), 10)
    ])

    elements.append(table)

    pdf.build(elements)

    buffer.seek(0)

    return buffer