"""
Tests mirror the test table in the assignment (Step 6).
The TextBee API is mocked, so tests never send a real SMS or need real keys.
Run with:  python manage.py test
"""
from unittest import mock

import requests
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import count_segments, normalize_phone
from .models import Contact, Message

API_KEY = 'textbee-key-XYZ123'
DEVICE_ID = 'dev123'
TEXTBEE_SETTINGS = dict(TEXTBEE_API_KEY=API_KEY, TEXTBEE_DEVICE_ID=DEVICE_ID)
PATCH = 'sms_app.textbee.requests.post'
PATCH_GET = 'sms_app.textbee.requests.get'


def fake_response(status=200, json_body=None):
    resp = mock.Mock()
    resp.status_code = status
    if json_body is None:
        resp.json.side_effect = ValueError
    else:
        resp.json.return_value = json_body
    return resp


def textbee_ok():
    """TextBee's /gateway/send-sms reply (HTTP 200): the message is queued for the phone."""
    return fake_response(200, {'data': {
        'success': True, 'message': 'SMS added to queue for processing',
        'smsBatchId': '66b1f2c3a4d5e6f7a8b9c0d2', 'recipientCount': 1,
    }})


def textbee_error(status, error):
    return fake_response(status, {'success': False, 'error': error})


@override_settings(**TEXTBEE_SETTINGS)
class SendSMSTests(TestCase):
    url = reverse('sms_app:compose')

    def post(self, recipient='09171234567', message='Hello from Django'):
        return self.client.post(self.url, {'recipient': recipient, 'message': message}, follow=True)

    @mock.patch(PATCH)
    def test_valid_number_and_message_is_submitted(self, post):
        post.return_value = textbee_ok()
        resp = self.post()

        self.assertContains(resp, 'submitted to TextBee')
        self.assertContains(resp, 'Delivery is not confirmed yet')  # no false "delivered" claim
        msg = Message.objects.get()
        self.assertEqual(msg.recipient, '+639171234567')
        self.assertEqual(msg.status, Message.Status.SUBMITTED)
        self.assertEqual(msg.provider, 'TextBee')
        self.assertEqual(msg.provider_message_id, '66b1f2c3a4d5e6f7a8b9c0d2')

        args, kwargs = post.call_args
        self.assertEqual(args[0], f'https://api.textbee.dev/api/v1/gateway/devices/{DEVICE_ID}/send-sms')
        self.assertEqual(kwargs['headers']['x-api-key'], API_KEY)
        self.assertEqual(kwargs['json'], {'recipients': ['+639171234567'], 'message': 'Hello from Django'})

    @override_settings(TEXTBEE_DEVICE_ID='')
    @mock.patch(PATCH_GET)
    @mock.patch(PATCH)
    def test_device_is_looked_up_when_not_set(self, post, get):
        get.return_value = fake_response(200, {'data': [
            {'_id': 'off1', 'enabled': False}, {'_id': 'phone2', 'enabled': True},
        ]})
        post.return_value = textbee_ok()
        self.assertContains(self.post(), 'submitted to TextBee')
        self.assertEqual(post.call_args.args[0], 'https://api.textbee.dev/api/v1/gateway/devices/phone2/send-sms')

    @override_settings(TEXTBEE_DEVICE_ID='')
    @mock.patch(PATCH_GET)
    @mock.patch(PATCH)
    def test_no_enabled_device_found_by_lookup(self, post, get):
        get.return_value = fake_response(200, {'data': [{'_id': 'off1', 'enabled': False}]})
        self.assertContains(self.post(), 'No phone is connected')
        post.assert_not_called()

    @mock.patch(PATCH)
    def test_unicode_message_is_sent_as_is(self, post):
        post.return_value = textbee_ok()
        self.post(message='Salamat 😀')
        self.assertEqual(post.call_args.kwargs['json']['message'], 'Salamat 😀')

    @mock.patch(PATCH)
    def test_empty_phone_number_is_rejected(self, post):
        resp = self.post(recipient='')
        self.assertContains(resp, 'enter the recipient')
        post.assert_not_called()
        self.assertFalse(Message.objects.exists())

    @mock.patch(PATCH)
    def test_empty_message_is_rejected(self, post):
        resp = self.post(message='   ')
        self.assertContains(resp, 'message cannot be empty')
        post.assert_not_called()

    @mock.patch(PATCH)
    def test_invalid_phone_number_is_rejected(self, post):
        for bad in ['12345', '0917abc4567', '0817123456', '+1 202 555 0123', '091712345678']:
            resp = self.post(recipient=bad)
            self.assertContains(resp, 'class="error"', msg_prefix=bad)
        post.assert_not_called()

    @mock.patch(PATCH)
    def test_too_long_message_is_rejected(self, post):
        resp = self.post(message='a' * 1000)
        self.assertContains(resp, 'too long')
        post.assert_not_called()

    @override_settings(TEXTBEE_API_KEY='')
    @mock.patch(PATCH)
    def test_missing_credentials(self, post):
        resp = self.post()
        self.assertContains(resp, 'not configured')
        post.assert_not_called()
        self.assertEqual(Message.objects.get().status, Message.Status.NOT_SUBMITTED)

    @mock.patch(PATCH)
    def test_incorrect_credentials_do_not_leak_secret(self, post):
        post.return_value = fake_response(401, {'error': 'Unauthorized'})
        resp = self.post()
        self.assertContains(resp, 'rejected our credentials')
        self.assertNotContains(resp, API_KEY)

    @mock.patch(PATCH)
    def test_unknown_device(self, post):
        post.return_value = fake_response(404, {'error': 'Device not found'})
        self.assertContains(self.post(), 'TEXTBEE_DEVICE_ID')

    @mock.patch(PATCH)
    def test_no_phone_connected(self, post):
        post.return_value = textbee_error(400, 'No enabled device found. Enable a device or pass a deviceId.')
        resp = self.post()
        self.assertContains(resp, 'No phone is connected')
        self.assertEqual(Message.objects.get().status, Message.Status.NOT_SUBMITTED)

    @mock.patch(PATCH)
    def test_email_not_verified(self, post):
        post.return_value = textbee_error(400, 'Please verify your email address')
        self.assertContains(self.post(), 'not verified')

    @mock.patch(PATCH, side_effect=requests.ConnectionError('boom'))
    def test_network_error(self, post):
        resp = self.post()
        self.assertContains(resp, 'Could not reach TextBee')
        self.assertEqual(Message.objects.get().status, Message.Status.NOT_SUBMITTED)

    @mock.patch(PATCH, side_effect=requests.Timeout())
    def test_timeout(self, post):
        self.assertContains(self.post(), 'took too long')

    @mock.patch(PATCH)
    def test_plan_limit_reached(self, post):
        post.return_value = fake_response(429, {'message': 'Daily limit reached'})
        self.assertContains(self.post(), 'sending limit was reached')

    @mock.patch(PATCH)
    def test_other_rejection_shows_reason(self, post):
        post.return_value = textbee_error(400, 'Something odd')
        self.assertContains(self.post(), 'Something odd')

    @mock.patch(PATCH)
    def test_success_false_in_body(self, post):
        post.return_value = fake_response(200, {'data': {'success': False, 'message': 'Something odd'}})
        resp = self.post()
        self.assertContains(resp, 'Something odd')
        self.assertEqual(Message.objects.get().status, Message.Status.NOT_SUBMITTED)

    @mock.patch(PATCH)
    def test_provider_server_error(self, post):
        post.return_value = fake_response(503)
        self.assertContains(self.post(), 'server error')

    @mock.patch(PATCH)
    def test_unexpected_response(self, post):
        post.return_value = fake_response(200)  # not JSON
        self.assertContains(self.post(), 'unexpected response')

    def test_form_has_csrf_token(self):
        self.assertContains(self.client.get(self.url), 'csrfmiddlewaretoken')


class HistoryTests(TestCase):
    def test_dashboard_counts(self):
        Message.objects.create(recipient='+639171234567', body='a', status=Message.Status.SUBMITTED)
        Message.objects.create(recipient='+639181234567', body='b', status=Message.Status.NOT_SUBMITTED,
                               error='TextBee rejected the message.')
        resp = self.client.get(reverse('sms_app:history'))
        self.assertEqual(resp.context['stats'], {'total': 2, 'submitted': 1, 'failed': 1})
        self.assertContains(resp, 'TextBee rejected the message.')

    def test_filter_by_status(self):
        Message.objects.create(recipient='+639171234567', body='ok-msg', status=Message.Status.SUBMITTED)
        Message.objects.create(recipient='+639181234567', body='bad-msg', status=Message.Status.NOT_SUBMITTED)
        resp = self.client.get(reverse('sms_app:history'), {'status': 'not_submitted'})
        self.assertContains(resp, 'bad-msg')
        self.assertNotContains(resp, 'ok-msg')


class ContactTests(TestCase):
    def test_add_contact_normalizes_phone(self):
        self.client.post(reverse('sms_app:contacts'), {'name': 'Juan', 'phone': '0917 123 4567'})
        self.assertEqual(Contact.objects.get().phone, '+639171234567')

    def test_duplicate_contact_rejected(self):
        Contact.objects.create(name='A', phone='+639171234567')
        resp = self.client.post(reverse('sms_app:contacts'), {'name': 'B', 'phone': '09171234567'})
        self.assertContains(resp, 'already exists')

    def test_delete_contact(self):
        c = Contact.objects.create(name='A', phone='+639171234567')
        self.client.post(reverse('sms_app:delete_contact', args=[c.pk]))
        self.assertFalse(Contact.objects.exists())

    def test_delete_requires_post(self):
        c = Contact.objects.create(name='A', phone='+639171234567')
        self.assertEqual(self.client.get(reverse('sms_app:delete_contact', args=[c.pk])).status_code, 405)


class HelperTests(TestCase):
    def test_normalize_phone_formats(self):
        for raw in ['09171234567', '9171234567', '639171234567', '+639171234567',
                    '+63 917 123 4567', '0917-123-4567']:
            self.assertEqual(normalize_phone(raw), '+639171234567', raw)

    def test_segment_counter(self):
        self.assertEqual(count_segments(''), 0)
        self.assertEqual(count_segments('a' * 160), 1)
        self.assertEqual(count_segments('a' * 161), 2)
        self.assertEqual(count_segments('😀' * 35), 1)   # unicode: 70 per part
        self.assertEqual(count_segments('é' * 70 + '😀'), 2)
