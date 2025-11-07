"""
SMS Alert Module
================
Handles SMS notifications using Twilio API.
Used by the main box detection system to send alerts with image URLs.
"""

import os
from dotenv import load_dotenv
from twilio.rest import Client

class SMSClient:
    def __init__(self, account_sid, auth_token, body, from_, to):
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.body = body
        self.from_ = from_
        self.to = to
        self.client = None

    def connect(self):
        self.client = Client(self.account_sid, self.auth_token)

    def send_message(self):
        if self.client:
            try:
                message = self.client.messages.create(
                    body=self.body,
                    from_=self.from_,
                    to=self.to
                )
                print(f"Message sent successfully with ID: {message.sid}")
            except Exception as e:
                print(f"Failed to send the message. Error: {str(e)}")
        else:
            print("Not connected to the client. Call connect() method first.")

if __name__ == "__main__":
    load_dotenv()

    account_sid = os.getenv('TWILIO_ACCOUNT_SID')
    auth_token = os.getenv('TWILIO_AUTH_TOKEN')
    body = os.getenv('TWILIO_SMS_BODY')
    from_ = os.getenv('TWILIO_PHONE_NUMBER')
    to = os.getenv('TO_PHONE_NUMBER')

    if not all([account_sid, auth_token, body, from_, to]):
        print("Please ensure all environment variables are set.")
    else:
        sms_client = SMSClient(account_sid.strip(), auth_token.strip(), body, from_.strip(), to.strip())
        sms_client.connect()
        sms_client.send_message()
