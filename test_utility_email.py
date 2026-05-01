#!/usr/bin/env python
"""
Test script for utility_functions.py send_otp_email function
"""
import sys
import os
import smtplib
from email.message import EmailMessage

def send_otp_email(email, otp):
    """Direct copy of the send_otp_email function from utility_functions.py"""
    FROM = 'noreply@qcomm.co'
    user = 'd4b5fb3e640d1b7d4a92'
    pwd='myid7KJjplTVxN9YX8fC'
    server_address = 'pro.turbo-smtp.com'
    port = 465
    smtp_use_ssl = True
    smtp_use_authentication = True
    smtp_use_tls = True

    TO = [email]
    SUBJECT = 'Otp for Qcomm Login'

    # HTML content with placeholders for icons (hosted URLs recommended)
    html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
        <meta charset="UTF-8">
        <title>OTP Email</title>
        </head>
        <body style="margin: 0; padding: 0; background-color: #f0f4f8; font-family: Arial, sans-serif;">
        <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f0f4f8; height: 100vh;">
            <tr>
            <td align="center" valign="middle">
                <table cellpadding="0" cellspacing="0" width="100%" style="max-width: 420px; background-color: #ffffff; padding: 40px; border-radius: 10px; box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);">
                <tr>
                    <td align="center">
                    <img src="https://qcomm.co/otp-email-assets/lock-logo.png" alt="OTP Icon" width="80" style="margin-bottom: 20px;">
                    <h2 style="font-size: 20px; font-weight: 600; color: #333; margin: 0;">One-Time Password (OTP)</h2>
                    <p style="font-size: 14px; color: #666; margin: 10px 0 20px;">Use the following OTP to securely log in to your account:</p>
                    <div style="font-size: 28px; font-weight: bold; letter-spacing: 10px; background-color: #1fc7b4; color: white; padding: 15px 0; border-radius: 40px; margin: 20px 0;">
                        {otp}
                    </div>
                    <p style="font-size: 14px; color: #444; margin: 10px 0;">
                        This OTP is valid for <strong>10 minutes</strong>.<br>Please do not share it with anyone.
                    </p>
                    <p style="font-size: 12px; color: #888; margin-top: 30px;">
                        If you did not request this, you can safely ignore this email or contact our support team.
                    </p>
                    <img src="https://qcomm.co/otp-email-assets/qlogo.png" alt="QComm Logo" width="100" style="margin-top: 15px;">
                    </td>
                </tr>
                </table>
            </td>
            </tr>
        </table>
        </body>
        </html>
        """

    try:
        if smtp_use_ssl:
            smtp_server = smtplib.SMTP_SSL(server_address, port)
        else:
            smtp_server = smtplib.SMTP(server_address, port)
            if smtp_use_tls:
                smtp_server.starttls()

        if smtp_use_authentication:
            smtp_server.login(user, pwd)

        for mailId in TO:
            email_msg = EmailMessage()
            email_msg['Subject'] = SUBJECT
            email_msg['From'] = FROM
            email_msg['To'] = mailId

            # Add plain text and HTML
            email_msg.set_content(f'Hi,\n\nYour OTP for Qcomm login is {otp}. This OTP is valid for 10 minutes.')
            email_msg.add_alternative(html_content, subtype='html')

            smtp_server.send_message(email_msg)

        smtp_server.quit()
        return("✅ OTP email sent successfully")

    except Exception as e:
        return("❌ Failed to send OTP email:", str(e))

def test_utility_email():
    """Test the send_otp_email function"""
    print("✅ Using direct function definition (no imports needed)")
    
    # Test email recipient - change this to your test email
    test_email = "your.email@example.com"  # Replace with actual test email
    test_otp = "123456"
    
    print("\n" + "=" * 60)
    print("Testing utility_functions.py send_otp_email function")
    print("=" * 60)
    print(f"   Email: {test_email}")
    print(f"   OTP: {test_otp}")
    print(f"   Function: utility_functions.send_otp_email")
    
    try:
        result = send_otp_email(test_email, test_otp)
        print(f"   ✅ Result: {result}")
    except Exception as e:
        print(f"   ❌ Error: {str(e)}")
        print(f"   Line: {sys.exc_info()[-1].tb_lineno}")
    
    print("\n" + "=" * 60)
    print("Test completed!")
    print("Check your email inbox for OTP messages.")
    print("=" * 60)

if __name__ == "__main__":
    if len(sys.argv) > 1:
        test_email = sys.argv[1]
        test_otp = sys.argv[2] if len(sys.argv) > 2 else "123456"
        
        print("=" * 60)
        print("Testing utility_functions.py send_otp_email function")
        print("=" * 60)
        print(f"   Email: {test_email}")
        print(f"   OTP: {test_otp}")
        print(f"   Function: utility_functions.send_otp_email")
        
        try:
            result = send_otp_email(test_email, test_otp)
            print(f"   ✅ Result: {result}")
        except Exception as e:
            print(f"   ❌ Error: {str(e)}")
            print(f"   Line: {sys.exc_info()[-1].tb_lineno}")
        
        print("\n" + "=" * 60)
        print("Test completed!")
        print("Check your email inbox for OTP messages.")
        print("=" * 60)
    else:
        print("Usage: python test_utility_email.py <email_address> [otp]")
        print("Example: python test_utility_email.py your.email@example.com 123456")
        print("\nOr run without arguments to see test structure:")
        test_utility_email()
