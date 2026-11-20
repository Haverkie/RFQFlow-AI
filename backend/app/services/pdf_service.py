import os
from datetime import datetime
from decimal import Decimal
from typing import Dict, Any, Optional
from jinja2 import Template
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from app.config import get_settings

settings = get_settings()

HTML_PDF_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  @page {
    size: A4;
    margin: 20mm 15mm 20mm 15mm;
  }
  body {
    font-family: 'Helvetica Neue', Helvetica, Arial, sans-serif;
    color: #171717;
    background-color: #FFFFFF;
    margin: 0;
    padding: 0;
    font-size: 11px;
    line-height: 1.4;
  }
  .header-table {
    width: 100%;
    margin-bottom: 25px;
    border-bottom: 2px solid #171717;
    padding-bottom: 15px;
  }
  .brand-title {
    font-size: 20px;
    font-weight: 700;
    color: #171717;
    margin: 0;
  }
  .brand-subtitle {
    font-size: 10px;
    color: #555555;
    margin-top: 3px;
  }
  .quote-badge {
    display: inline-block;
    background-color: #D6FF64;
    color: #171717;
    padding: 4px 8px;
    font-weight: 700;
    font-size: 12px;
    border-radius: 4px;
  }
  .meta-table {
    width: 100%;
    margin-bottom: 20px;
  }
  .meta-col {
    vertical-align: top;
    width: 50%;
  }
  .meta-title {
    font-weight: 700;
    font-size: 10px;
    text-transform: uppercase;
    color: #777777;
    margin-bottom: 4px;
  }
  .meta-content {
    font-size: 11px;
    color: #171717;
    line-height: 1.5;
  }
  .items-table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 15px;
    margin-bottom: 20px;
  }
  .items-table th {
    background-color: #171717;
    color: #FFFFFF;
    font-weight: 600;
    text-align: left;
    padding: 8px 6px;
    font-size: 10px;
    text-transform: uppercase;
  }
  .items-table td {
    padding: 8px 6px;
    border-bottom: 1px solid #E5E5E5;
    font-size: 10px;
  }
  .text-right {
    text-align: right;
  }
  .text-center {
    text-align: center;
  }
  .totals-table {
    width: 45%;
    margin-left: auto;
    border-collapse: collapse;
    margin-bottom: 25px;
  }
  .totals-table td {
    padding: 5px 6px;
    font-size: 10px;
  }
  .totals-table tr.grand-total {
    border-top: 2px solid #171717;
    border-bottom: 2px solid #171717;
    font-weight: 700;
    font-size: 13px;
    background-color: #F7F7F4;
  }
  .terms-box {
    background-color: #F7F7F4;
    border: 1px solid #E5E5E5;
    border-radius: 4px;
    padding: 12px;
    margin-top: 20px;
  }
  .terms-title {
    font-weight: 700;
    font-size: 11px;
    margin-bottom: 5px;
  }
  .footer {
    margin-top: 30px;
    padding-top: 10px;
    border-top: 1px solid #E5E5E5;
    font-size: 9px;
    color: #888888;
    text-align: center;
  }
</style>
</head>
<body>

<table class="header-table">
  <tr>
    <td style="width: 60%;">
      <h1 class="brand-title">{{ org.name }}</h1>
      <div class="brand-subtitle">{{ org.business_address or 'Industrial Automation & Supply Division' }}</div>
      <div class="brand-subtitle">GSTIN: <strong>{{ org.gstin or '27AABCU9603R1ZM' }}</strong> | Email: {{ org.email or 'contact@haverkie.ai' }}</div>
    </td>
    <td style="width: 40%; text-align: right; vertical-align: top;">
      <span class="quote-badge">FORMAL QUOTATION</span>
      <div style="font-size: 14px; font-weight: 700; margin-top: 6px;">{{ quote.quotation_number }} (Rev {{ quote.current_revision_number }})</div>
      <div style="color: #666; font-size: 10px;">Date: {{ quote.created_at.strftime('%d-%b-%Y') if quote.created_at else 'Today' }}</div>
      <div style="color: #666; font-size: 10px;">Valid Until: {{ quote.valid_until_date or '30 days from issue' }}</div>
    </td>
  </tr>
</table>

<table class="meta-table">
  <tr>
    <td class="meta-col">
      <div class="meta-title">Quotation Prepared For:</div>
      <div class="meta-content">
        <strong>{{ customer.company_name }}</strong><br>
        Attn: {{ customer.contact_person or customer.email }}<br>
        {{ customer.billing_address or customer.shipping_address or 'Delivery Location: Pune, Maharashtra' }}<br>
        GSTIN: {{ customer.gstin or 'Unregistered / Direct Delivery' }}<br>
        Place of Supply: {{ quote.place_of_supply }}
      </div>
    </td>
    <td class="meta-col" style="padding-left: 20px;">
      <div class="meta-title">Commercial Summary:</div>
      <div class="meta-content">
        Currency: <strong>{{ quote.currency }}</strong><br>
        Payment Terms: <strong>{{ quote.payment_terms }}</strong><br>
        Delivery Terms: <strong>{{ quote.delivery_terms }}</strong><br>
        Tax Mode: <strong>{{ 'Interstate (IGST)' if quote.is_interstate else 'Intrastate (CGST + SGST)' }}</strong>
      </div>
    </td>
  </tr>
</table>

<table class="items-table">
  <thead>
    <tr>
      <th style="width: 5%;">#</th>
      <th style="width: 40%;">Description & Specifications</th>
      <th style="width: 10%;" class="text-center">HSN</th>
      <th style="width: 10%;" class="text-right">Qty</th>
      <th style="width: 12%;" class="text-right">Unit Price</th>
      <th style="width: 8%;" class="text-right">Disc %</th>
      <th style="width: 15%;" class="text-right">Amount ({{ quote.currency }})</th>
    </tr>
  </thead>
  <tbody>
    {% for item in quote.line_items %}
    <tr>
      <td>{{ item.line_number }}</td>
      <td>
        <strong>{{ item.item_name }}</strong>
        {% if item.description %}
        <div style="color: #555; font-size: 9px; margin-top: 2px;">{{ item.description }}</div>
        {% endif %}
      </td>
      <td class="text-center">{{ item.hsn_code or '8481' }}</td>
      <td class="text-right">{{ item.quantity }} {{ item.unit }}</td>
      <td class="text-right">{{ "%.2f"|format(item.unit_price) }}</td>
      <td class="text-right">{{ "%.1f"|format(item.discount_percent) }}%</td>
      <td class="text-right">{{ "%.2f"|format(item.taxable_amount) }}</td>
    </tr>
    {% endfor %}
  </tbody>
</table>

<table class="totals-table">
  <tr>
    <td>Taxable Subtotal:</td>
    <td class="text-right">{{ quote.currency }} {{ "%.2f"|format(quote.taxable_amount) }}</td>
  </tr>
  {% if quote.is_interstate %}
  <tr>
    <td>IGST:</td>
    <td class="text-right">{{ quote.currency }} {{ "%.2f"|format(quote.igst_amount) }}</td>
  </tr>
  {% else %}
  <tr>
    <td>CGST:</td>
    <td class="text-right">{{ quote.currency }} {{ "%.2f"|format(quote.cgst_amount) }}</td>
  </tr>
  <tr>
    <td>SGST:</td>
    <td class="text-right">{{ quote.currency }} {{ "%.2f"|format(quote.sgst_amount) }}</td>
  </tr>
  {% endif %}
  {% if quote.shipping_amount > 0 %}
  <tr>
    <td>Freight / Shipping:</td>
    <td class="text-right">{{ quote.currency }} {{ "%.2f"|format(quote.shipping_amount) }}</td>
  </tr>
  {% endif %}
  <tr class="grand-total">
    <td>Grand Total:</td>
    <td class="text-right">{{ quote.currency }} {{ "%.2f"|format(quote.grand_total_amount) }}</td>
  </tr>
</table>

<div class="terms-box">
  <div class="terms-title">Terms & Conditions:</div>
  <div style="font-size: 9.5px; color: #444; white-space: pre-line;">
    {{ quote.customer_notes or org.default_quotation_terms or '1. Validity: 30 days from date of issue.\n2. Taxes: GST extra as specified.\n3. Payment: As agreed in terms.' }}
  </div>
</div>

<div class="footer">
  RFQFlow AI by Haverkie AI • System-Generated Certified Quotation • For inquiries email {{ org.email or 'support@haverkie.ai' }}
</div>

</body>
</html>
"""


class PDFService:
    @staticmethod
    def generate_quotation_pdf(
        quotation: Any,
        customer: Any,
        organization: Any,
        output_dir: Optional[str] = None
    ) -> str:
        """
        Renders quotation data to a professional branded PDF.
        Returns the absolute file path of the generated PDF.
        """
        storage_dir = output_dir or os.path.abspath(os.path.join(settings.STORAGE_PATH, "quotations"))
        os.makedirs(storage_dir, exist_ok=True)

        filename = f"Quotation_{quotation.quotation_number}_Rev{quotation.current_revision_number}.pdf"
        output_path = os.path.join(storage_dir, filename)

        template = Template(HTML_PDF_TEMPLATE)
        rendered_html = template.render(
            quote=quotation,
            customer=customer,
            org=organization
        )

        try:
            from weasyprint import HTML
            HTML(string=rendered_html).write_pdf(output_path)
            return output_path
        except Exception as e:
            # Fallback to ReportLab for robustness in constrained environments
            return PDFService._generate_reportlab_fallback(
                output_path, quotation, customer, organization
            )

    @staticmethod
    def _generate_reportlab_fallback(
        output_path: str,
        quotation: Any,
        customer: Any,
        organization: Any
    ) -> str:
        doc = SimpleDocTemplate(output_path, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        story = []
        styles = getSampleStyleSheet()

        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#171717'),
            spaceAfter=4
        )
        body_style = ParagraphStyle(
            'Body',
            parent=styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#171717'),
            leading=12
        )

        story.append(Paragraph(f"<b>{organization.name}</b>", title_style))
        story.append(Paragraph(f"Quotation: {quotation.quotation_number} (Rev {quotation.current_revision_number})", body_style))
        story.append(Paragraph(f"Customer: {customer.company_name} | GSTIN: {customer.gstin or 'N/A'}", body_style))
        story.append(Spacer(1, 15))

        table_data = [["#", "Item Description", "Qty", "Unit Price", "Taxable Amount"]]
        for item in quotation.line_items:
            table_data.append([
                str(item.line_number),
                str(item.item_name),
                f"{item.quantity} {item.unit}",
                f"{quotation.currency} {float(item.unit_price):.2f}",
                f"{quotation.currency} {float(item.taxable_amount):.2f}"
            ])

        table_data.append(["", "", "", "Grand Total:", f"{quotation.currency} {float(quotation.grand_total_amount):.2f}"])

        t = Table(table_data, colWidths=[25, 260, 70, 85, 100])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#171717')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CCCCCC')),
        ]))
        story.append(t)
        doc.build(story)
        return output_path
