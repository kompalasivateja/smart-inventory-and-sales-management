from io import BytesIO
from xml.sax.saxutils import escape

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def build_invoice_pdf(sale):
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, title=sale.invoice_number)
    styles = getSampleStyleSheet()

    # Paragraph reads markup, so user-entered text must be escaped
    customer = escape(sale.customer_name or "Walk-in customer")
    created = timezone.localtime(sale.created_at)

    rows = [["Product", "Qty", "Price", "GST %", "Amount"]]
    for item in sale.items.select_related("product"):
        rows.append([
            Paragraph(escape(item.product.name), styles["BodyText"]),
            item.quantity,
            f"{item.unit_price:.2f}",
            f"{item.tax_rate:.2f}",
            f"{item.line_total:.2f}",
        ])
    rows += [
        ["", "", "", "Subtotal", f"{sale.subtotal:.2f}"],
        ["", "", "", "GST", f"{sale.tax_total:.2f}"],
        ["", "", "", "Total (Rs.)", f"{sale.total:.2f}"],
    ]

    table = Table(rows, colWidths=[200, 45, 75, 75, 80], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#172554")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (3, -1), (-1, -1), "Helvetica-Bold"),
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LINEBELOW", (0, 0), (-1, -4), 0.5, colors.HexColor("#d5dbe6")),
        ("LINEABOVE", (3, -1), (-1, -1), 1, colors.black),
    ]))

    doc.build([
        Paragraph("Smart Inventory - Sales Invoice", styles["Title"]),
        Paragraph(f"Invoice: {sale.invoice_number}", styles["Normal"]),
        Paragraph(f"Date: {created:%d-%m-%Y %H:%M}", styles["Normal"]),
        Paragraph(f"Customer: {customer}", styles["Normal"]),
        Spacer(1, 18),
        table,
    ])
    buffer.seek(0)
    return buffer
