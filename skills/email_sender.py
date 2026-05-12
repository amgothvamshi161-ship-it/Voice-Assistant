import smtplib
from email.message import EmailMessage
from config import EMAIL_ADDRESS, EMAIL_PASSWORD

def send_email(recipient: str, message_body: str) -> str:
    """
    Sends an email using SMTP.
    Note: Requires an App Password if using Gmail.
    """
    if not EMAIL_ADDRESS or not EMAIL_PASSWORD or EMAIL_ADDRESS == "your_email@gmail.com":
        return "Email credentials are not configured. Please add them to the dot env file."
        
    try:
        msg = EmailMessage()
        msg.set_content(message_body)
        msg['Subject'] = "Message from Voice Assistant"
        msg['From'] = EMAIL_ADDRESS
        msg['To'] = recipient

        # Using Gmail's SMTP server as default
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
        return f"Email successfully sent to {recipient}."
    except Exception as e:
        print(f"Email Error: {e}")
        return "I was unable to send the email due to an error."
