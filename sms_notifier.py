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
    """
    Twilio SMS notification client for sending alerts.

    A simple wrapper around Twilio's REST API for sending SMS messages.
    Used by the main detection system to send box detection alerts.

    Attributes:
        account_sid (str): Twilio Account SID
        auth_token (str): Twilio Auth Token
        body (str): SMS message body
        from_ (str): Sender phone number (Twilio number)
        to (str): Recipient phone number
        client (Client): Twilio REST API client (initialized by connect())
    """

    def __init__(self, account_sid, auth_token, body, from_, to):
        """
        Initialize SMS client with Twilio credentials and message details.

        Args:
            account_sid (str): Twilio Account SID (from Twilio Console)
            auth_token (str): Twilio Auth Token (from Twilio Console)
            body (str): SMS message body text
            from_ (str): Sender phone number (must be a Twilio number, format: +1234567890)
            to (str): Recipient phone number (format: +1234567890)
        """
        self.account_sid = account_sid
        self.auth_token = auth_token
        self.body = body
        self.from_ = from_
        self.to = to
        self.client = None  # Initialized by connect()

    def connect(self):
        """
        Establish connection to Twilio REST API.

        Creates an authenticated Twilio client using the account SID and auth token.
        Must be called before send_message().
        """
        self.client = Client(self.account_sid, self.auth_token)

    def send_message(self):
        """
        Send SMS message via Twilio API.

        Sends the configured SMS message from the sender to the recipient.
        Prints success message with message SID or error details if sending fails.

        Returns:
            None

        Raises:
            Exception: If Twilio API call fails (e.g., invalid credentials,
                       insufficient balance, invalid phone numbers)

        Note:
            Must call connect() before calling this method.
        """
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
