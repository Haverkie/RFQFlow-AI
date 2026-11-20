import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def generate_sample_rfq():
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../sample_files"))
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "sample_industrial_rfq.pdf")

    doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    story = []
    styles = getSampleStyleSheet()

    header_style = ParagraphStyle(
        'HeaderStyle',
        parent=styles['Heading1'],
        fontSize=18,
        textColor=colors.HexColor('#171717'),
        spaceAfter=6
    )
    meta_style = ParagraphStyle(
        'MetaStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#333333'),
        leading=14
    )
    section_style = ParagraphStyle(
        'SectionStyle',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=colors.HexColor('#171717'),
        spaceBefore=14,
        spaceAfter=8
    )

    story.append(Paragraph("<b>APEX INDUSTRIAL MACHINERY LTD.</b>", header_style))
    story.append(Paragraph("Procurement & Engineering Division<br/>Plot 44, MIDC Bhosari Industrial Area, Pune, Maharashtra 411026<br/>GSTIN: 27AABCA1234P1Z5 | Email: procurement@apexindustrial.com", meta_style))
    story.append(Spacer(1, 15))

    story.append(Paragraph("<b>REQUEST FOR QUOTATION (RFQ)</b>", ParagraphStyle('RfqTitle', parent=styles['Heading1'], fontSize=14, textColor=colors.HexColor('#171717'))))
    story.append(Paragraph("<b>RFQ Reference:</b> RFQ-2026-APX01<br/><b>Date:</b> 19-Nov-2026<br/><b>Contact Person:</b> Rajesh Sharma (Head of Procurement)<br/><b>Contact Number:</b> +91 98200 12345<br/><b>Delivery Destination:</b> Works Unit 2, Chakan Industrial Phase II, Pune, Maharashtra", meta_style))
    story.append(Spacer(1, 15))

    story.append(Paragraph("<b>Scope of Supply & Required Technical Specifications:</b>", section_style))

    table_data = [
        ["Item", "Description & Technical Requirements", "Qty", "UOM", "Required Delivery"],
        [
            "1",
            "ISO 15552 Pneumatic Cylinder\n• Bore: 50mm, Stroke: 100mm\n• Double Acting with magnetic piston\n• Adjustable end-position cushioning\n• Port size: G1/4",
            "10",
            "PCS",
            "Within 15 days"
        ],
        [
            "2",
            "5/2 Way Single Solenoid Directional Control Valve\n• Operating Voltage: 24V DC with LED indicator\n• Port Size: 1/4\" BSP\n• Spring return, manual override\n• Working pressure: 1.5 - 8.0 bar",
            "5",
            "PCS",
            "Within 15 days"
        ],
        [
            "3",
            "Industrial Digital Pressure Transmitter / Sensor\n• Pressure Range: 0 to 10 Bar gauge\n• Output: 4-20 mA (2-wire)\n• Process Connection: G 1/4\" Male thread\n• Wetted parts: Stainless Steel 316L",
            "2",
            "PCS",
            "Within 15 days"
        ]
    ]

    t = Table(table_data, colWidths=[30, 290, 45, 45, 110])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#171717')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
    ]))
    story.append(t)
    story.append(Spacer(1, 15))

    story.append(Paragraph("<b>Special Instructions & Commercial Conditions:</b>", section_style))
    story.append(Paragraph(
        "1. Material test certificates (MTC) to standard EN 10204 3.1 must accompany the delivery.<br/>"
        "2. Please provide GST breakdown (CGST + SGST or IGST) along with HSN codes for each line.<br/>"
        "3. Quotation must state validity period, lead time, and payment terms.<br/>"
        "4. Standard seaworthy/industrial wooden box packaging required.",
        meta_style
    ))

    doc.build(story)
    print(f"[Sample RFQ] Generated sample RFQ PDF at: {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    generate_sample_rfq()
