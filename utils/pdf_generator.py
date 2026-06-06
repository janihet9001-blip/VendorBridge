"""
PDF Generator Utility Module
Handles generation of PDF documents for Invoices and Purchase Orders
"""

from fpdf import FPDF
from datetime import datetime


def generate_invoice_pdf(invoice_data):
    """Generate PDF for Invoice

    Args:
        invoice_data: dict with keys:
            invoice_number, vendor_name, vendor_gst,
            amount, tax_amount, grand_total,
            rfq_title, quantity

    Returns:
        bytes — ready for st.download_button or email attachment
    """
    pdf = FPDF()
    pdf.add_page()

    # ── Header ───────────────────────────────────────────────────────────────
    pdf.set_font("Arial", "B", 20)
    pdf.cell(0, 10, "VendorBridge", ln=True, align="C")

    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 5, "Procurement & Vendor Management System", ln=True, align="C")

    # ── Title ────────────────────────────────────────────────────────────────
    pdf.set_font("Arial", "B", 14)
    pdf.ln(10)
    pdf.cell(0, 10, "INVOICE", ln=True, align="C")

    # ── Invoice meta ─────────────────────────────────────────────────────────
    pdf.set_font("Arial", "", 10)
    pdf.ln(5)
    pdf.cell(50, 5, f"Invoice #: {invoice_data.get('invoice_number', 'N/A')}")
    pdf.cell(0, 5, f"Date: {datetime.now().strftime('%Y-%m-%d')}", ln=True)

    # ── Vendor details ───────────────────────────────────────────────────────
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 5, "VENDOR DETAILS", ln=True)

    pdf.set_font("Arial", "", 9)
    pdf.cell(0, 4, f"Name: {invoice_data.get('vendor_name', 'N/A')}", ln=True)
    pdf.cell(0, 4, f"GST:  {invoice_data.get('vendor_gst', 'N/A')}", ln=True)

    # ── Line items table ─────────────────────────────────────────────────────
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 5, "LINE ITEMS", ln=True)

    pdf.set_font("Arial", "B", 9)
    pdf.cell(80, 6, "Description", border=1)
    pdf.cell(20, 6, "Qty",        border=1, align="C")
    pdf.cell(35, 6, "Unit Price", border=1, align="R")
    pdf.cell(35, 6, "Amount",     border=1, align="R", ln=True)

    pdf.set_font("Arial", "", 9)
    quantity   = invoice_data.get('quantity', 1) or 1
    amount     = invoice_data.get('amount', 0) or 0
    unit_price = amount / quantity

    pdf.cell(80, 6, str(invoice_data.get('rfq_title', 'Item'))[:40], border=1)
    pdf.cell(20, 6, str(quantity),          border=1, align="C")
    pdf.cell(35, 6, f"Rs {unit_price:.2f}", border=1, align="R")
    pdf.cell(35, 6, f"Rs {amount:.2f}",     border=1, align="R", ln=True)

    # ── Totals ───────────────────────────────────────────────────────────────
    pdf.ln(5)
    tax         = invoice_data.get('tax_amount', 0) or 0
    grand_total = invoice_data.get('grand_total', 0) or 0

    pdf.set_font("Arial", "", 10)
    pdf.cell(120, 6, "Subtotal:")
    pdf.cell(0,   6, f"Rs {amount:.2f}", align="R", ln=True)

    pdf.cell(120, 6, "GST (18%):")
    pdf.cell(0,   6, f"Rs {tax:.2f}", align="R", ln=True)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(120, 6, "GRAND TOTAL:")
    pdf.cell(0,   6, f"Rs {grand_total:.2f}", align="R", ln=True)

    # ── Footer ───────────────────────────────────────────────────────────────
    pdf.ln(10)
    pdf.set_font("Arial", "", 8)
    pdf.cell(0, 5, "Payment Terms: Net 30 days", ln=True)
    pdf.cell(0, 5, "Thank you for your business!", ln=True)

    # FIXED: modern fpdf2 returns bytes directly — no .encode() needed
    return bytes(pdf.output())


def generate_po_pdf(po_data):
    """Generate PDF for Purchase Order

    Args:
        po_data: dict with keys:
            po_number, po_date, vendor (dict with company_name/email/phone/address),
            rfq_title, rfq_description, quantity, unit_price,
            subtotal, gst_rate, gst_amount, grand_total,
            delivery_days, notes

    Returns:
        bytes — ready for st.download_button
    """
    pdf = FPDF()
    pdf.add_page()

    # ── Header ───────────────────────────────────────────────────────────────
    pdf.set_font("Arial", "B", 20)
    pdf.cell(0, 10, "VendorBridge", ln=True, align="C")

    pdf.set_font("Arial", "", 10)
    pdf.cell(0, 5, "Procurement & Vendor Management System", ln=True, align="C")

    # ── Title ────────────────────────────────────────────────────────────────
    pdf.set_font("Arial", "B", 14)
    pdf.ln(10)
    pdf.cell(0, 10, "PURCHASE ORDER", ln=True, align="C")

    # ── PO meta ──────────────────────────────────────────────────────────────
    pdf.set_font("Arial", "", 10)
    pdf.ln(5)
    pdf.cell(50, 5, f"PO #:  {po_data.get('po_number', 'N/A')}")
    pdf.cell(0,  5, f"Date:  {po_data.get('po_date', datetime.now().strftime('%Y-%m-%d'))}", ln=True)

    # ── Vendor details ───────────────────────────────────────────────────────
    vendor = po_data.get('vendor', {})
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 5, "VENDOR DETAILS", ln=True)

    pdf.set_font("Arial", "", 9)
    pdf.cell(0, 4, f"Company: {vendor.get('company_name', 'N/A')}", ln=True)
    pdf.cell(0, 4, f"Email:   {vendor.get('email', 'N/A')}",        ln=True)
    pdf.cell(0, 4, f"Phone:   {vendor.get('phone', 'N/A')}",        ln=True)
    pdf.cell(0, 4, f"Address: {vendor.get('address', 'N/A')}",      ln=True)

    # ── Item description ─────────────────────────────────────────────────────
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 5, "ITEM DETAILS", ln=True)

    pdf.set_font("Arial", "", 9)
    desc = po_data.get('rfq_description') or po_data.get('rfq_title', 'N/A')
    pdf.multi_cell(0, 4, f"Description: {desc}")
    pdf.cell(0, 4, f"Delivery Days: {po_data.get('delivery_days', 'N/A')}", ln=True)
    if po_data.get('notes'):
        pdf.cell(0, 4, f"Notes: {po_data.get('notes')}", ln=True)

    # ── Line items table ─────────────────────────────────────────────────────
    pdf.ln(5)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(0, 5, "LINE ITEMS", ln=True)

    pdf.set_font("Arial", "B", 9)
    pdf.cell(80, 6, "Description", border=1)
    pdf.cell(20, 6, "Qty",        border=1, align="C")
    pdf.cell(35, 6, "Unit Price", border=1, align="R")
    pdf.cell(35, 6, "Amount",     border=1, align="R", ln=True)

    pdf.set_font("Arial", "", 9)
    quantity   = po_data.get('quantity', 1)   or 1
    unit_price = po_data.get('unit_price', 0) or 0
    subtotal   = po_data.get('subtotal', 0)   or (quantity * unit_price)

    pdf.cell(80, 6, str(po_data.get('rfq_title', 'Item'))[:40], border=1)
    pdf.cell(20, 6, str(quantity),           border=1, align="C")
    pdf.cell(35, 6, f"Rs {unit_price:.2f}",  border=1, align="R")
    pdf.cell(35, 6, f"Rs {subtotal:.2f}",    border=1, align="R", ln=True)

    # ── Totals ───────────────────────────────────────────────────────────────
    pdf.ln(5)
    gst_amount  = po_data.get('gst_amount', 0)  or 0
    grand_total = po_data.get('grand_total', 0) or 0

    pdf.set_font("Arial", "", 10)
    pdf.cell(120, 6, "Subtotal:")
    pdf.cell(0,   6, f"Rs {subtotal:.2f}", align="R", ln=True)

    gst_rate = po_data.get('gst_rate', 18)
    pdf.cell(120, 6, f"GST ({gst_rate}%):")
    pdf.cell(0,   6, f"Rs {gst_amount:.2f}", align="R", ln=True)

    pdf.set_font("Arial", "B", 10)
    pdf.cell(120, 6, "GRAND TOTAL:")
    pdf.cell(0,   6, f"Rs {grand_total:.2f}", align="R", ln=True)

    # ── Footer ───────────────────────────────────────────────────────────────
    pdf.ln(10)
    pdf.set_font("Arial", "", 8)
    pdf.cell(0, 5, "Please acknowledge receipt of this Purchase Order.", ln=True)
    pdf.cell(0, 5, "Thank you for your business!", ln=True)

    # FIXED: modern fpdf2 returns bytes directly — no .encode() needed
    return bytes(pdf.output())