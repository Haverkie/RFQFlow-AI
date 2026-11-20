import os
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle


def generate_complex_rfq():
    output_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../sample_files"))
    os.makedirs(output_dir, exist_ok=True)
    pdf_path = os.path.join(output_dir, "complex_industrial_rfq.pdf")

    # Document margins
    doc = SimpleDocTemplate(
        pdf_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    story = []
    styles = getSampleStyleSheet()

    # Custom styles
    primary_charcoal = colors.HexColor('#171717')
    muted_charcoal = colors.HexColor('#333333')
    border_gray = colors.HexColor('#D1D5DB')
    header_bg = colors.HexColor('#222222')
    sub_bg = colors.HexColor('#F3F4F6')

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=15,
        leading=18,
        textColor=primary_charcoal,
        alignment=0
    )
    subtitle_style = ParagraphStyle(
        'SubTitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=12,
        textColor=muted_charcoal
    )
    badge_style = ParagraphStyle(
        'Badge',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        leading=12,
        textColor=colors.white,
        alignment=1
    )
    section_title = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=primary_charcoal,
        spaceBefore=10,
        spaceAfter=5
    )
    cell_bold = ParagraphStyle(
        'CellBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8,
        leading=10,
        textColor=primary_charcoal
    )
    cell_regular = ParagraphStyle(
        'CellRegular',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=10,
        textColor=muted_charcoal
    )
    cell_spec = ParagraphStyle(
        'CellSpec',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=7.5,
        leading=9.5,
        textColor=primary_charcoal
    )
    note_style = ParagraphStyle(
        'NoteText',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        leading=11,
        textColor=muted_charcoal
    )

    # PAGE 1: Corporate Header & Metadata
    header_data = [
        [
            Paragraph("<b>BHARAT HEAVY PROCESS & AUTOMATION CORP.</b><br/>"
                      "<i>EPC & Turnkey Industrial Automation Division</i><br/>"
                      "Global Engineering Complex, Block C, MIDC Pimpri, Pune, Maharashtra 411018<br/>"
                      "GSTIN: 27AAACB9988D1Z2 | CIN: L29100MH2004PLC145890", subtitle_style),
            Paragraph("<b>FORMAL ENQUIRY</b><br/><font size='7' color='#555'>ISO 9001:2015 CERTIFIED</font>", title_style)
        ]
    ]
    header_table = Table(header_data, colWidths=[380, 160])
    header_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
    ]))
    story.append(header_table)
    story.append(HRFlowable(width="100%", thickness=1.5, color=primary_charcoal, spaceBefore=4, spaceAfter=8))

    # Document Reference Grid
    meta_data = [
        [
            Paragraph("<b>RFQ Reference No:</b>", cell_bold),
            Paragraph("BHP-RFQ-2026-ENG-8842", cell_regular),
            Paragraph("<b>Enquiry Date:</b>", cell_bold),
            Paragraph("20-Nov-2026", cell_regular)
        ],
        [
            Paragraph("<b>Project Title:</b>", cell_bold),
            Paragraph("Automated Slurry Transfer & Cylinder Manifold PKG-4", cell_regular),
            Paragraph("<b>Quotation Due Date:</b>", cell_bold),
            Paragraph("28-Nov-2026 (5:00 PM IST)", cell_regular)
        ],
        [
            Paragraph("<b>Contact Engineer:</b>", cell_bold),
            Paragraph("Er. Rajesh Sharma (Sr. Procurement Lead)", cell_regular),
            Paragraph("<b>Direct Contact:</b>", cell_bold),
            Paragraph("+91 98200 12345 | rajesh.sharma@bharatheavyprocess.com", cell_regular)
        ],
        [
            Paragraph("<b>Billing Address:</b>", cell_bold),
            Paragraph("Plot 88, Sector 12, Pimpri, Pune, MH 411018 (GST: 27AAACB9988D1Z2)", cell_regular),
            Paragraph("<b>Delivery Location:</b>", cell_bold),
            Paragraph("Expansion Site Unit 3, Talegaon MIDC, Pune, Maharashtra 410507", cell_regular)
        ]
    ]
    meta_table = Table(meta_data, colWidths=[105, 175, 105, 155])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), sub_bg),
        ('GRID', (0, 0), (-1, -1), 0.5, border_gray),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 10))

    story.append(Paragraph("<b>1. SCOPE OF TECHNICAL SUPPLY & REQUISITION SCHEDULE</b>", section_title))
    story.append(Paragraph("Please provide your lowest formal commercial quotation for the equipment detailed below. All units must be brand new, un-refurbished, and compliant with relevant IS/ISO/IEC standards.", note_style))
    story.append(Spacer(1, 6))

    # Multi-item Technical Table (7 Complex Line Items)
    items_data = [
        [
            Paragraph("<b>Item</b>", cell_bold),
            Paragraph("<b>Technical Equipment Description & Requisite Specifications</b>", cell_bold),
            Paragraph("<b>Qty</b>", cell_bold),
            Paragraph("<b>UOM</b>", cell_bold),
            Paragraph("<b>Target Lead Time</b>", cell_bold)
        ],
        [
            Paragraph("<b>1.0</b>", cell_bold),
            Paragraph("<b>Standard ISO 15552 Pneumatic Cylinder (Double Acting)</b><br/>"
                      "• Bore: <b>50mm</b>, Stroke Length: <b>100mm</b><br/>"
                      "• Cushioning: Adjustable end-position pneumatic cushioning both ends<br/>"
                      "• Magnet: Integrated magnetic piston ring for reed switch position sensing<br/>"
                      "• Port Size: G1/4 BSP Female | Working Medium: Compressed filtered air (max 10 Bar)", cell_spec),
            Paragraph("<b>12</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("10-14 Days", cell_regular)
        ],
        [
            Paragraph("<b>2.0</b>", cell_bold),
            Paragraph("<b>Tie-Rod Heavy Duty Pneumatic Cylinder (High Load Series)</b><br/>"
                      "• Bore: <b>63mm</b>, Stroke Length: <b>200mm</b>, Action: Double Acting<br/>"
                      "• Rod Specification: Hard chrome-plated C45 steel piston rod, ground & polished<br/>"
                      "• Port Size: G3/8 | Ambient Temp Range: -10°C to +80°C | Tie-rod reinforced", cell_spec),
            Paragraph("<b>6</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("10-14 Days", cell_regular)
        ],
        [
            Paragraph("<b>3.0</b>", cell_bold),
            Paragraph("<b>5/2 Way Single Solenoid Directional Control Valve</b><br/>"
                      "• Operating Coil Voltage: <b>24V DC</b> (with IP65 DIN connector & surge LED indicator)<br/>"
                      "• Port Thread: <b>1/4\" BSP</b> | Flow Capacity: ~950 L/min<br/>"
                      "• Actuation: Internal pilot-operated, spring return with locking manual override", cell_spec),
            Paragraph("<b>8</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("7-10 Days", cell_regular)
        ],
        [
            Paragraph("<b>4.0</b>", cell_bold),
            Paragraph("<b>Stainless Steel 316 2-Piece Flanged Ball Valve</b><br/>"
                      "• Nominal Diameter: <b>2 Inch (DN50)</b> | Pressure Class: <b>ANSI 150# RF Flanged</b><br/>"
                      "• Body & Trim Material: Investment Cast CF8M / SS316, PTFE Seats, Blow-out proof stem<br/>"
                      "• Test Standard: API 598 Fire-safe design API 607, Lever operated", cell_spec),
            Paragraph("<b>4</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("14-20 Days", cell_regular)
        ],
        [
            Paragraph("<b>5.0</b>", cell_bold),
            Paragraph("<b>High Efficiency IE3 3-Phase Induction Motor</b><br/>"
                      "• Rated Power: <b>10 HP (7.5 kW)</b> | Pole: <b>4-Pole (1440 RPM nominal)</b><br/>"
                      "• Electrical Supply: <b>415V AC ±10%, 50 Hz</b>, 3-Phase | Efficiency Class: <b>IE3 Premium</b><br/>"
                      "• Mounting: B3 Foot Mounted, Cast Iron Frame (Frame size 132M), Enclosure IP55", cell_spec),
            Paragraph("<b>2</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("14-21 Days", cell_regular)
        ],
        [
            Paragraph("<b>6.0</b>", cell_bold),
            Paragraph("<b>Industrial Digital Pressure Transmitter / Sensor</b><br/>"
                      "• Calibrated Measuring Range: <b>0 to 10 Bar gauge</b> (0 - 1.0 MPa)<br/>"
                      "• Analog Output: <b>4-20 mA DC (2-Wire Loop Powered)</b> | Supply: 12-30V DC<br/>"
                      "• Process Wetted Parts: Stainless Steel 316L Diaphragm | Process Connection: G 1/4\" Male", cell_spec),
            Paragraph("<b>4</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("7-10 Days", cell_regular)
        ],
        [
            Paragraph("<b>7.0</b>", cell_bold),
            Paragraph("<b>External Hydraulic Gear Pump (Group 2 Series)</b><br/>"
                      "• Geometric Displacement: <b>14.0 cc/rev</b> | Continuous Pressure: Up to 210 Bar<br/>"
                      "• Flange Mount: European Standard 4-Bolt Flange | Shaft: 1:8 Tapered keyed shaft<br/>"
                      "• Rotation: Clockwise (viewed from shaft end) | Ports: Flanged ports for hydraulic fluid", cell_spec),
            Paragraph("<b>2</b>", cell_bold),
            Paragraph("PCS", cell_regular),
            Paragraph("14-21 Days", cell_regular)
        ],
    ]

    items_table = Table(items_data, colWidths=[28, 332, 35, 45, 100])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), header_bg),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, border_gray),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#FAFAFA')]),
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),
        ('ALIGN', (2, 0), (2, -1), 'CENTER'),
        ('ALIGN', (3, 0), (3, -1), 'CENTER'),
        ('ALIGN', (4, 0), (4, -1), 'CENTER'),
    ]))
    story.append(items_table)

    # PAGE BREAK FOR COMPLEXITY
    story.append(PageBreak())

    # PAGE 2: Engineering Quality Clauses, GST, Commercial Terms & Sign-off
    story.append(Paragraph("<b>BHARAT HEAVY PROCESS & AUTOMATION CORP. — RFQ NO: BHP-RFQ-2026-ENG-8842 (PAGE 2 OF 2)</b>", ParagraphStyle('Page2Header', parent=styles['Normal'], fontName='Helvetica-Bold', fontSize=8, textColor=muted_charcoal)))
    story.append(HRFlowable(width="100%", thickness=0.8, color=border_gray, spaceBefore=4, spaceAfter=10))

    story.append(Paragraph("<b>2. MANDATORY QUALITY & ENGINEERING COMPLIANCE CRITERIA</b>", section_title))
    quality_text = (
        "<b>2.1 Inspection & Material Certification:</b> All pressure-retaining components and valves must be delivered with "
        "inspection test certificates in full compliance with <b>EN 10204 Type 3.1</b>. Factory hydrostatic test records and PMI "
        "(Positive Material Identification) reports for SS316 castings are mandatory.<br/>"
        "<b>2.2 Electrical & Environmental Standard:</b> Electric motor units must strictly adhere to IEC 60034-30-1 Premium "
        "Efficiency (IE3) rating. Nameplate must reflect IS/IEC certifications and insulation Class F (Temp rise Class B).<br/>"
        "<b>2.3 Third Party Inspection (TPI):</b> Purchaser reserves the right to conduct stage-wise or pre-dispatch inspection "
        "through approved agencies (Bureau Veritas / TÜV SÜD / DNV). Supplier must notify 7 working days prior to final testing."
    )
    story.append(Paragraph(quality_text, note_style))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>3. COMMERCIAL, STATUTORY & INVOICING TERMS</b>", section_title))
    comm_data = [
        [
            Paragraph("<b>Goods & Services Tax (GST):</b>", cell_bold),
            Paragraph("Destination state is <b>Maharashtra (State Code: 27)</b>. If supplier is within Maharashtra, quote CGST (9%) + SGST (9%). If interstate, quote IGST (18%). All line items must declare corresponding 8-digit HSN codes.", note_style)
        ],
        [
            Paragraph("<b>Pricing Basis:</b>", cell_bold),
            Paragraph("Prices must be quoted on <b>FOR Destination basis</b> (delivered to Talegaon MIDC, Pune works) inclusive of transit insurance, seaworthy packing, and standard freight.", note_style)
        ],
        [
            Paragraph("<b>Quotation Validity:</b>", cell_bold),
            Paragraph("Offers must remain strictly firm and valid for a minimum of <b>45 calendar days</b> from the RFQ closing date.", note_style)
        ],
        [
            Paragraph("<b>Payment Terms:</b>", cell_bold),
            Paragraph("100% payment through electronic wire transfer (RTGS/NEFT) within <b>30 days</b> of material receipt, inspection, and formal engineering acceptance at site.", note_style)
        ],
        [
            Paragraph("<b>Liquidated Damages (LD):</b>", cell_bold),
            Paragraph("0.5% per week of delayed delivery, up to a maximum ceiling of 5% of the total order value.", note_style)
        ],
        [
            Paragraph("<b>Warranty & Guarantee:</b>", cell_bold),
            Paragraph("18 months from the date of physical supply or 12 months from the date of plant commissioning, whichever occurs earlier.", note_style)
        ]
    ]
    comm_table = Table(comm_data, colWidths=[130, 410])
    comm_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, border_gray),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ('BACKGROUND', (0, 0), (0, -1), sub_bg),
    ]))
    story.append(comm_table)
    story.append(Spacer(1, 14))

    # Engineering Sign-Off Box
    story.append(Paragraph("<b>4. AUTHORIZED PROCUREMENT APPROVALS</b>", section_title))
    sign_data = [
        [
            Paragraph("<b>Prepared & Compiled By:</b><br/><br/>"
                      "__________________________<br/>"
                      "<b>Er. Ananya Deshmukh</b><br/>"
                      "Executive Engineer — Projects<br/>"
                      "Mechanical Systems Requisition", cell_regular),
            Paragraph("<b>Technically Evaluated By:</b><br/><br/>"
                      "__________________________<br/>"
                      "<b>Vikramaditya Rao</b><br/>"
                      "Chief Engineering Consultant<br/>"
                      "Plant Automation & Hydraulics", cell_regular),
            Paragraph("<b>Commercial Clearance & Issued By:</b><br/><br/>"
                      "__________________________<br/>"
                      "<b>Rajesh Sharma</b><br/>"
                      "Head — Strategic Procurement<br/>"
                      "Bharat Heavy Process Corp.", cell_regular),
        ]
    ]
    sign_table = Table(sign_data, colWidths=[180, 180, 180])
    sign_table.setStyle(TableStyle([
        ('BOX', (0, 0), (-1, -1), 1, primary_charcoal),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
        ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ('RIGHTPADDING', (0, 0), (-1, -1), 8),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#FAFAFA')),
    ]))
    story.append(sign_table)
    story.append(Spacer(1, 10))

    footer_text = Paragraph(
        "<font size='7' color='#666666'>CONFIDENTIAL NOTICE: This document and its accompanying technical requisitions contain proprietary information intended solely for authorized industrial bidders. Unauthorized reproduction, distribution, or alteration is strictly prohibited under applicable commercial laws.</font>",
        note_style
    )
    story.append(footer_text)

    doc.build(story)
    print(f"[Complex RFQ] Generated 2-page complex RFQ PDF at: {pdf_path}")
    return pdf_path


if __name__ == "__main__":
    generate_complex_rfq()
