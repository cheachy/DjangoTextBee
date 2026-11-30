"""
TextBee SMS gateway API client - https://textbee.dev/docs

TextBee turns an Android phone into an SMS gateway. Our app calls TextBee's
cloud API with an API key; TextBee pushes the message to the linked Android
phone, and the phone sends it from its own SIM.

    GET  https://api.textbee.dev/api/v1/gateway/devices                      -> linked phones
    POST https://api.textbee.dev/api/v1/gateway/devices/{device_id}/send-sms -> submit an SMS
    Header: x-api-key: {api_key}
    Body:   {"recipients": ["+639171234567"], "message": "..."}

A successful request returns HTTP 200:
    {"data": {"success": true, "message": "SMS added to queue for processing",
              "smsBatchId": "...", "recipientCount": 1}}
That means the message was QUEUED for the phone to send. Queued is NOT delivered.

Every error raised here has a ``user_message`` that is safe to show on screen.
"""
import logging

import requests
from django.conf import settings

from .errors import SMSAuthError, SMSConfigError, SMSNetworkError, SMSRejectedError, SendResult

logger = logging.getLogger(__name__)

BASE_URL = 'https://api.textbee.dev/api/v1/gateway'


def _config():
    api_key = settings.TEXTBEE_API_KEY.strip()
    if not api_key:
        raise SMSConfigError(
            'The SMS gateway is not configured. Ask the administrator to set '
            'TEXTBEE_API_KEY in the .env file.'
        )
    return api_key, settings.TEXTBEE_DEVICE_ID.strip()


def _headers(api_key):
    return {'x-api-key': api_key, 'Accept': 'application/json', 'User-Agent': 'TextDash/1.0'}


def _find_device(api_key):
    """No TEXTBEE_DEVICE_ID set: use the first enabled phone linked to the account."""
    response = requests.get(f'{BASE_URL}/devices', headers=_headers(api_key), timeout=settings.SMS_TIMEOUT)
    if response.status_code == 401:
        raise SMSAuthError('TextBee rejected our credentials. Check TEXTBEE_API_KEY.')
    try:
        devices = response.json()['data']
    except (ValueError, KeyError, TypeError):
        raise SMSRejectedError('TextBee sent an unexpected response.')
    for device in devices or []:
        if isinstance(device, dict) and device.get('enabled') and device.get('_id'):
            return str(device['_id'])
    raise SMSRejectedError('No phone is connected to TextBee. Open the TextBee app on the Android phone '
                           'and make sure it is linked and enabled in the TextBee dashboard.')


def _error_text(response):
    """Read the reason from TextBee's error body; it may also not be JSON."""
    try:
        body = response.json()
    except ValueError:
        return ''
    if not isinstance(body, dict):
        return ''
    parts = []
    for key in ('error', 'message'):
        value = body.get(key)
        if isinstance(value, list):
            parts.extend(str(v) for v in value)
        elif value:
            parts.append(str(value))
    return '; '.join(dict.fromkeys(parts))[:200]  # dict.fromkeys drops duplicates


def _rejection_message(text):
    """Turn TextBee's reason into a friendly, specific message."""
    lower = text.lower()
    if 'no enabled device' in lower or 'device disabled' in lower or 'disabled' in lower:
        return ('No phone is connected to TextBee. Open the TextBee app on the Android phone '
                'and make sure it is linked and enabled in the TextBee dashboard.')
    if 'invalid device id' in lower:
        return 'TEXTBEE_DEVICE_ID is not a valid device ID. Copy it again from the TextBee dashboard.'
    if 'verif' in lower:
        return 'The TextBee account email is not verified yet. Check your inbox for the verification link.'
    if 'recipient' in lower or 'number' in lower:
        return 'TextBee says the phone number is invalid.'
    return f'TextBee rejected the message. Reason: {text or "unknown error"}'


def send_sms(recipient, message):
    """Submit one SMS to TextBee. Returns SendResult or raises SMSError.

    ``recipient`` must be in +639XXXXXXXXX format (see forms.normalize_phone).
    """
    api_key, device_id = _config()
    payload = {'recipients': [recipient], 'message': message}

    try:
        if not device_id:
            device_id = _find_device(api_key)
        response = requests.post(
            f'{BASE_URL}/devices/{device_id}/send-sms',
            json=payload,
            headers=_headers(api_key),
            timeout=settings.SMS_TIMEOUT,
        )
    except requests.Timeout:
        raise SMSNetworkError('TextBee took too long to respond. Please try again.')
    except requests.RequestException as exc:
        logger.warning('TextBee connection error: %s', exc.__class__.__name__)
        raise SMSNetworkError('Could not reach TextBee. Check your internet connection.')

    status = response.status_code
    if status == 401:
        raise SMSAuthError('TextBee rejected our credentials. Check TEXTBEE_API_KEY.')
    if status == 403:
        raise SMSAuthError('TextBee refused the request. This account may not be allowed to send messages.')
    if status == 404:
        raise SMSConfigError('TextBee could not find the phone in TEXTBEE_DEVICE_ID. '
                             'Copy the device ID again from the TextBee dashboard.')
    if status == 429:
        text = _error_text(response)
        logger.warning('TextBee limit: %s', text)
        raise SMSRejectedError('The TextBee sending limit was reached (free plan: 50 per day, 300 per month). '
                               'Wait and try again later.')
    if status >= 500:
        raise SMSNetworkError(f'TextBee had a server error (HTTP {status}). Try again later.')
    if status not in (200, 201):
        text = _error_text(response)
        logger.warning('TextBee HTTP %s: %s', status, text)
        raise SMSRejectedError(_rejection_message(text))

    try:
        data = response.json()['data']
        ok = bool(data.get('success'))
    except (ValueError, KeyError, TypeError, AttributeError):
        raise SMSRejectedError('TextBee sent an unexpected response.')

    if not ok:
        text = str(data.get('message') or data.get('error') or '')
        logger.warning('TextBee not accepted: %s', text)
        raise SMSRejectedError(_rejection_message(text))
    return SendResult(message_id=str(data.get('smsBatchId') or ''))
