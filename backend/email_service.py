"""
Email Notification Service for Health Checkup Reminders
"""

import smtplib
from datetime import datetime
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import List

# Gmail SMTP Configuration
# IMPORTANT: Use App Password, not regular Gmail password
# Enable 2FA and generate App Password: https://myaccount.google.com/apppasswords
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_EMAIL = "your-email@gmail.com"  # Replace with your Gmail
SMTP_PASSWORD = "your-app-password"  # Replace with Gmail App Password

# Email templates
EMAIL_TEMPLATES = {
    "checkup_reminder": """
    <html>
        <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f4f4f4;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px;">
                <h2 style="color: #6366f1;">🏥 MedIntel Health Reminder</h2>
                <p>Dear {name},</p>
                <p style="font-size: 16px; line-height: 1.6;">
                    This is a reminder that <strong>today is your scheduled checkup day</strong> for:
                </p>
                <ul style="font-size: 16px; line-height: 1.8;">
                    {checkup_list}
                </ul>
                <p style="color: #ef4444; font-weight: bold;">
                    Please complete your checkup as soon as possible.
                </p>
                <p style="margin-top: 20px;">
                    Stay healthy,<br>
                    <strong>MedIntel Team</strong>
                </p>
            </div>
        </body>
    </html>
    """,
    
    "missed_checkup": """
    <html>
        <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f4f4f4;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px;">
                <h2 style="color: #ef4444;">⚠️ Missed Checkup Alert</h2>
                <p>Dear {name},</p>
                <p style="font-size: 16px; line-height: 1.6;">
                    You <strong>missed your scheduled checkup</strong> on {missed_date} for:
                </p>
                <ul style="font-size: 16px; line-height: 1.8;">
                    {checkup_list}
                </ul>
                <p style="color: #ef4444; font-weight: bold;">
                    Please schedule your checkup as soon as possible to maintain your health monitoring.
                </p>
                <p style="margin-top: 20px;">
                    Your health is our priority,<br>
                    <strong>MedIntel Team</strong>
                </p>
            </div>
        </body>
    </html>
    """,
    
    "partial_checkup": """
    <html>
        <body style="font-family: Arial, sans-serif; padding: 20px; background-color: #f4f4f4;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px;">
                <h2 style="color: #f59e0b;">📋 Incomplete Checkup Notice</h2>
                <p>Dear {name},</p>
                <p style="font-size: 16px; line-height: 1.6;">
                    You have completed <strong>{completed}</strong> but still need to complete:
                </p>
                <ul style="font-size: 16px; line-height: 1.8;">
                    {pending_list}
                </ul>
                <p style="color: #f59e0b; font-weight: bold;">
                    Please complete your remaining checkup to ensure comprehensive health monitoring.
                </p>
                <p style="margin-top: 20px;">
                    Complete care matters,<br>
                    <strong>MedIntel Team</strong>
                </p>
            </div>
        </body>
    </html>
    """
}


def send_email(to_email: str, subject: str, html_content: str) -> bool:
    """
    Send email using Gmail SMTP
    
    Returns True if successful, False otherwise
    """
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['From'] = SMTP_EMAIL
        msg['To'] = to_email
        msg['Subject'] = subject
        
        # Attach HTML content
        html_part = MIMEText(html_content, 'html')
        msg.attach(html_part)
        
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Email sent successfully to {to_email}")
        return True
    
    except Exception as e:
        print(f"❌ Failed to send email to {to_email}: {str(e)}")
        return False


def send_checkup_reminder(name: str, email: str, checkups: List[str]) -> bool:
    """Send today's checkup reminder email"""
    checkup_list = "".join([f"<li>✅ {checkup}</li>" for checkup in checkups])
    html_content = EMAIL_TEMPLATES["checkup_reminder"].format(
        name=name or "Patient",
        checkup_list=checkup_list
    )
    subject = "🏥 MedIntel: Today is Your Checkup Day"
    return send_email(email, subject, html_content)


def send_missed_checkup(name: str, email: str, missed_date: str, checkups: List[str]) -> bool:
    """Send missed checkup alert email"""
    checkup_list = "".join([f"<li>⚠️ {checkup}</li>" for checkup in checkups])
    html_content = EMAIL_TEMPLATES["missed_checkup"].format(
        name=name or "Patient",
        missed_date=missed_date,
        checkup_list=checkup_list
    )
    subject = "⚠️ MedIntel: Missed Checkup Alert"
    return send_email(email, subject, html_content)


def send_partial_checkup(name: str, email: str, completed: str, pending: List[str]) -> bool:
    """Send partial checkup notification email"""
    pending_list = "".join([f"<li>⏳ {item}</li>" for item in pending])
    html_content = EMAIL_TEMPLATES["partial_checkup"].format(
        name=name or "Patient",
        completed=completed,
        pending_list=pending_list
    )
    subject = "📋 MedIntel: Incomplete Checkup Notice"
    return send_email(email, subject, html_content)


# Test function
if __name__ == "__main__":
    # Test email sending (update SMTP credentials first!)
    print("Testing email service...")
    send_checkup_reminder(
        name="John Doe",
        email="test@example.com",
        checkups=["Blood Pressure Check", "Blood Sugar Test"]
    )
