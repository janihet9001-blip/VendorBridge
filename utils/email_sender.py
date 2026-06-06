"""
Email Sender Utility Module
Handles sending emails for Invoices
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import os
import logging
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)


def send_invoice_email(to_email: str, pdf_bytes: bytes, invoice_number: str) -> bool:
    """Send invoice email with PDF attachment

    Args:
        to_email:       Recipient email address
        pdf_bytes:      PDF file as bytes
        invoice_number: Invoice number used in subject and filename

    Returns:
        True if sent successfully, False otherwise
    """
    try:
        smtp_host = os.getenv('SMTP_HOST', 'smtp.gmail.com')
        smtp_port = int(os.getenv('SMTP_PORT', 587))
        smtp_user = os.getenv('SMTP_USER', '')
        smtp_pass = os.getenv('SMTP_PASS', '')

        if not smtp_user or not smtp_pass:
            logger.error("SMTP credentials not configured in .env file")
            return False

        # Ensure pdf_bytes is actually bytes
        if not isinstance(pdf_bytes, (bytes, bytearray)):
            logger.error(f"pdf_bytes is type {type(pdf_bytes)}, expected bytes")
            return False

        msg = MIMEMultipart()
        msg['From']    = smtp_user
        msg['To']      = to_email
        msg['Subject'] = f"Invoice: {invoice_number} — VendorBridge"

        body = f"""Dear Vendor,

Please find attached your invoice {invoice_number}.

Please process payment according to the terms mentioned in the invoice.

Thank you for your business!

Best regards,
VendorBridge Team
Procurement & Vendor Management System
"""
        msg.attach(MIMEText(body, 'plain'))

        # Attach PDF — pdf_bytes is already bytes, no encoding needed
        pdf_attachment = MIMEApplication(pdf_bytes, _subtype="pdf")
        pdf_attachment['Content-Disposition'] = (
            f'attachment; filename="{invoice_number}.pdf"'
        )
        msg.attach(pdf_attachment)

        # FIXED: use SMTP (STARTTLS) for port 587, SMTP_SSL for port 465
        if smtp_port == 465:
            with smtplib.SMTP_SSL(smtp_host, smtp_port) as server:
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)
        else:
            # Port 587 — standard Gmail / most providers
            with smtplib.SMTP(smtp_host, smtp_port) as server:
                server.ehlo()
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(msg)

        logger.info(f"Invoice {invoice_number} sent to {to_email}")
        return True

    except Exception as e:
        logger.error(f"Failed to send invoice email: {e}")
        return False