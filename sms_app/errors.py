"""
Errors and results used by the TextBee SMS client.

Every error has a ``user_message`` that is safe to show on screen:
it never contains API keys, tokens or the request data.
"""
from dataclasses import dataclass


class SMSError(Exception):
    default_message = 'The SMS could not be sent.'

    def __init__(self, user_message=None):
        self.user_message = user_message or self.default_message
        super().__init__(self.user_message)


class SMSConfigError(SMSError):
    default_message = 'The SMS gateway is not configured. Ask the administrator to check the .env file.'


class SMSAuthError(SMSError):
    default_message = 'The SMS provider rejected our credentials.'


class SMSNetworkError(SMSError):
    default_message = 'Could not reach the SMS provider. Check your internet connection and try again.'


class SMSRejectedError(SMSError):
    default_message = 'The SMS provider rejected the message.'


@dataclass
class SendResult:
    message_id: str
