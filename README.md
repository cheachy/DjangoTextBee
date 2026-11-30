# TextDash: Django SMS Sender (TextBee SMS Gateway API)

IT 120 – Integrative Programming and Technologies · Group Assignment

TextDash is a Django web application that lets a user type a recipient's phone number and a message, then sends it as a real SMS through the [**TextBee SMS gateway API**](https://textbee.dev/docs). The app validates the input, calls TextBee's REST API, and tells the user clearly whether the message was **submitted** or **not submitted**, and why. It never claims a message was delivered.

**Why TextBee instead of Twilio?** Trial accounts of international gateways (Twilio, Infobip) often fail to deliver to Philippine numbers, because local networks block unregistered sender names. TextBee is an SMS gateway with a REST API like Twilio's, but the message is sent by an Android phone linked to our TextBee account, using that phone's own Philippine SIM. Delivery is therefore reliable, and the free plan (50 SMS per day, 300 per month) is enough for this project.

**Intended users:** students, small organisations and anyone who needs to send SMS from a web page. In this project the users are the group members, sending to authorised test recipients.

---

## Group members and responsibilities

| Member | Responsibility |
|---|---|
| _Charmie Rafols_ | Django project setup, models, views, URLs and application logic |
| _Lavieen Alvarez_ | User interface (templates, CSS, JS), forms, validation and user feedback |
| _Axcel Rey Necesito_ | TextBee integration, automated tests, README and demo video |

> Replace the names above. Each member should commit their own part so the GitHub history shows the contributions.

---

## Main features

**Core**
- SMS form with a recipient phone number field, a message field and a **Send SMS** button (CSRF-protected).
- Sending through the TextBee SMS gateway API (`POST https://api.textbee.dev/api/v1/gateway/devices/{device_id}/send-sms`).
- Input validation:
  - The phone number must not be empty or contain letters, and must be a valid PH mobile number (`09xxxxxxxxx`, `9xxxxxxxxx`, `639xxxxxxxxx`, `+63 9xx xxx xxxx`). It is normalised to `+639xxxxxxxxx`.
  - The message must not be empty and must be at most 918 characters (6 SMS parts).
- Error handling for missing or incorrect API credentials, no phone connected, an unknown device ID, an unverified account, network failures and timeouts, free-plan limits, rejected messages and TextBee server errors. Error messages never show the API key.
- Honest status reporting: after sending, the app says **"submitted to TextBee. Delivery is not confirmed yet."** A successful API call only means TextBee *queued* the message for the phone to send.

**Additional features**
1. **Message history and dashboard**: every attempt is saved (including failed ones, with the reason), with totals for submitted and not-submitted messages, plus a filter by status.
2. **Contact management**: save, delete and pick contacts when composing, or click **Message** on a contact.
3. **Character and SMS-part counter**: a live count that understands normal text (160/153 characters per part) and emoji/Unicode (70/67 per part).
4. **Live message preview**: a phone-style bubble that shows the message as it is typed.
5. **Double-send protection**: the button disables while sending, and the page redirects after sending (Post/Redirect/Get), so refreshing does not resend.

---

## Technologies and dependencies

| Technology | Purpose |
|---|---|
| Python 3.12+ | Language |
| Django 6.1 | Web framework (views, forms, ORM, CSRF, messages framework) |
| requests | Sends HTTP requests to the TextBee REST API |
| python-dotenv | Loads secrets from a local `.env` file |
| SQLite | Stores message history and contacts |
| HTML / CSS / vanilla JS | User interface (no external CDN; supports light and dark mode) |
| TextBee + Android phone | SMS gateway (the phone sends the SMS from its own SIM) |

All versions are pinned in `requirements.txt`.

---

## Project structure

```
SMSApp-DjangoTwilio/
├── manage.py
├── requirements.txt
├── .env.example          # safe template: placeholders only
├── .gitignore            # excludes .env, venv, db.sqlite3, __pycache__
├── sms_project/          # Django project (settings, root urls)
└── sms_app/              # Django app
    ├── textbee.py        # TextBee API client + error mapping
    ├── errors.py         # safe-to-display error classes
    ├── forms.py          # SMSForm, ContactForm, phone normaliser, segment counter
    ├── models.py         # Message (history), Contact
    ├── views.py          # compose, history, contacts
    ├── urls.py
    ├── admin.py
    ├── tests.py          # 29 automated tests (TextBee is mocked)
    ├── templates/sms_app/  base, compose, history, contacts
    └── static/sms_app/     style.css, compose.js
```

---

## SMS workflow

1. The user opens the app at `/`.
2. The user enters a recipient number, or picks a saved contact.
3. The user types a message. The counter and preview update live.
4. On **Send SMS**, `SMSForm` validates the number and the message. If either is invalid, the form is shown again with the errors, and **nothing is sent**.
5. The view calls `textbee.send_sms()`, which sends `POST https://api.textbee.dev/api/v1/gateway/devices/{TEXTBEE_DEVICE_ID}/send-sms` with the header `x-api-key: {TEXTBEE_API_KEY}` and the JSON body `{"recipients": ["+639…"], "message": "…"}`. If `TEXTBEE_DEVICE_ID` is empty, the app first looks up the linked phone with `GET /gateway/devices`.
6. TextBee replies with `{"data": {"success": true, "smsBatchId": "…"}}`, meaning the message is queued, and pushes it to the linked Android phone, which sends it from its SIM. `success: false`, or an HTTP error, is turned into a safe, readable error.
7. The app saves a `Message` record:
   - On success, the status is **Submitted** and TextBee's `smsBatchId` is stored. The user sees a green "submitted, delivery not confirmed yet" message.
   - On failure, the status is **Not submitted** and the reason is stored. The user sees a red message that explains what went wrong.
8. **History** shows every attempt with totals, and the recipient checks their phone to confirm delivery.

---

## Installation and setup

```bash
# 1. Get the code
git clone https://github.com/cheachy/SMSApp-DjangoTwilio.git
cd SMSApp-DjangoTwilio

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Create your secrets file
copy .env.example .env         # Windows
# cp .env.example .env         # macOS / Linux
#   then edit .env (see "Configuring TextBee" below)

# 5. Create the database
python manage.py migrate
```

### Environment variables

| Variable | Required | Description |
|---|---|---|
| `TEXTBEE_API_KEY` | yes | From the TextBee dashboard (*API Keys > Generate API Key*) |
| `TEXTBEE_DEVICE_ID` | recommended | The ID of the linked Android phone (*Devices* panel). Empty = the app looks up the first enabled phone |
| `DJANGO_SECRET_KEY` | recommended | Any long random string |
| `DJANGO_DEBUG` | no | `True` for development (default) |
| `DJANGO_ALLOWED_HOSTS` | no | Default `127.0.0.1,localhost` |
| `SMS_TIMEOUT` | no | Request timeout in seconds (default 15) |

To generate a secret key:
`python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"`

---

## Configuring TextBee (the SMS provider)

1. Sign up for free at **https://app.textbee.dev/register** and verify your email. Sending fails until it is verified.
2. On an **Android phone (Android 7 or newer)** with a SIM and load, download the TextBee app from **https://textbee.dev/download** and install it (allow "install unknown apps"). On Android 15+, also open *App info > ⋮ > Allow restricted settings* so it may send SMS.
3. Open the app, grant the SMS permissions, and link it to your account: either *Sign in with textbee* and approve the code in the dashboard, or scan the QR code shown in the dashboard.
4. In the dashboard, open **API Keys > Generate API Key** and copy the key into `TEXTBEE_API_KEY` in `.env`. The full key is shown only once.
5. Copy the phone's ID from the **Devices** panel into `TEXTBEE_DEVICE_ID`. If empty, the app uses the first enabled phone.
6. Keep the phone **on, online and with load** while sending. SMS are sent from that phone's number and charged to its SIM like normal texts.
7. Only send to **authorised test recipients**: group members who agreed to receive test messages.

> 🔒 **Security:** the key lives only in `.env`, which is ignored by git. Never paste it into code, commits, screenshots or the demo video. If the key leaks, delete it in the TextBee dashboard and generate a new one.

---

## Running the application

```bash
python manage.py runserver
```

Open **http://127.0.0.1:8000/**.

| Page | URL |
|---|---|
| Send SMS | `/` |
| History and dashboard | `/history/` |
| Contacts | `/contacts/` |
| Django admin (optional, `python manage.py createsuperuser` first) | `/admin/` |

---

## Testing

### Automated tests

```bash
python manage.py test
```

The tests mock the TextBee API, so they need no keys and never send a real SMS. **Result: 29 tests, all passing.**

### Test cases (from the assignment's test table)

| # | Test case | Input | Expected result | Result |
|---|---|---|---|---|
| 1 | Valid phone number and message | `09171234567`, "Hello" | Submitted to TextBee. The app shows "submitted, delivery not confirmed yet"; `recipients` is `["+639171234567"]` with the `x-api-key` header | ✅ Pass |
| 2 | Empty phone number | `""` | Rejected with "Please enter the recipient's phone number." Nothing is sent | ✅ Pass |
| 3 | Empty message | `"   "` | Rejected with "The message cannot be empty." Nothing is sent | ✅ Pass |
| 4 | Invalid phone number | `12345`, `0917abc4567`, `0817123456`, `+1 202…` | Validation error shown. Nothing is sent | ✅ Pass |
| 5 | Message too long | 1000 characters | Rejected with "message is too long" | ✅ Pass |
| 6 | Missing credentials | empty `TEXTBEE_API_KEY` | "The SMS gateway is not configured…". No request is made | ✅ Pass |
| 7 | Incorrect credentials | HTTP 401 | "TextBee rejected our credentials". The API key is **not** shown | ✅ Pass |
| 8 | Unknown device | HTTP 404 | "TextBee could not find the phone in TEXTBEE_DEVICE_ID" | ✅ Pass |
| 9 | No phone connected | HTTP 400 "No enabled device found" | "No phone is connected to TextBee…" | ✅ Pass |
| 10 | Email not verified | HTTP 400 | "The TextBee account email is not verified yet" | ✅ Pass |
| 11 | Network error / timeout | no internet | "Could not reach TextBee…" / "took too long" | ✅ Pass |
| 12 | Free-plan limit | HTTP 429 | "The TextBee sending limit was reached…" | ✅ Pass |
| 13 | Other rejection | HTTP 400 / `success: false` | "TextBee rejected the message. Reason: …" | ✅ Pass |
| 14 | Provider server error / bad response | HTTP 503 / not JSON | "server error, try again later" / "unexpected response" | ✅ Pass |
| 15 | Successful response | `success: true` | Status is **Submitted**, never "Delivered" | ✅ Pass |
| 16 | Device lookup / emoji | empty `TEXTBEE_DEVICE_ID`, "Salamat 😀" | First enabled phone is used; message sent unchanged | ✅ Pass |
| 17 | CSRF | form page | Token present in every POST form | ✅ Pass |
| 18 | History and dashboard | mixed attempts | Correct totals; filter works; failure reason shown | ✅ Pass |
| 19 | Contacts | add, duplicate, delete | Number normalised, duplicate rejected, delete is POST-only | ✅ Pass |

### Manual end-to-end test (real SMS)

1. Put your real TextBee API key in `.env`, and make sure the linked Android phone is on and online.
2. Send to a group member's phone (an **authorised test recipient**). The page should say "submitted to TextBee…".
3. Confirm the SMS arrives on that phone. It comes from the gateway phone's number.
4. Turn off Wi-Fi on the PC and send again. The page should say "Could not reach TextBee…".
5. Change `TEXTBEE_API_KEY` to a wrong value, restart the server and send again. The page should say "TextBee rejected our credentials".

_Record your own results from the manual test here before submitting._

---

## Known limitations

- **The gateway phone must stay on.** If the Android phone is off or offline, TextBee keeps the message waiting until the phone comes back.
- **Free plan limits:** 50 SMS per day, 300 per month and one phone. When the limit is reached, the app shows *"The TextBee sending limit was reached"*.
- **SIM load is used:** each SMS is a normal text from the phone's SIM, charged by its network (free with an unlimited-text promo).
- **No delivery confirmation in the app.** The app reports **Submitted** when TextBee queues the message. Delivery is confirmed on the recipient's phone (or in the TextBee dashboard).
- **Long messages** (over 160 characters, or 70 with emoji) are sent as several parts.
- **Philippine mobile numbers only** (`+639…`), by design for this project.
- **No user login.** It is a single-user development app and is not hardened for public deployment (`DEBUG`, `SECRET_KEY` and `ALLOWED_HOSTS` must be set properly before deploying).
