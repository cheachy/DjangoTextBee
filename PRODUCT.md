# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary audience is the IT 120 instructor grading the group assignment, plus viewers of a 3–10 minute demo video. They must understand the app's purpose, the send workflow, validation and feedback at a glance. Secondary users are the group members, who send test SMS to authorised recipients.

## Product Purpose

TextDash is a Django web app for sending a single SMS: enter a Philippine mobile number and a message, the app validates it, submits it through the TextBee SMS gateway API, and reports honestly whether the message was submitted or not (never claiming delivery). Success means a clear, working demo that scores well on the assignment rubric (UI/usability, validation, error feedback, extra features).

## Positioning

Messages are sent through TextBee, which relays them to a linked Android phone that sends from its own Philippine SIM, so delivery to PH numbers is reliable where trial international gateways failed.

## Operating Context

Runs locally (`python manage.py runserver`) on a Windows laptop, viewed in a desktop browser and screen-recorded for the demo. Pages: Send SMS (`/`), History dashboard (`/history/`), Contacts (`/contacts/`).

## Capabilities and Constraints

- Compose form: recipient phone (PH mobile, normalised to +639…) and message (max 918 chars, 6 parts); CSRF-protected; Post/Redirect/Get.
- Live character and SMS-part counter, live message preview, contact picker, double-send protection.
- History with totals (total / submitted / not submitted) and a status filter; failed attempts show the reason.
- Contacts: add, delete, "Message" shortcut.
- Status vocabulary is fixed: "Submitted" and "Not submitted". Never "Delivered".
- Form field names, element IDs used by compose.js, and texts asserted in tests must be preserved.
- Web fonts from Google Fonts are allowed.

## Brand Commitments

Name: **TextDash**. The user asked for a white/light-based interface suited to a messaging app.

## Evidence on Hand

No logos, screenshots or testimonials exist. Do not invent usage numbers or claims.

## Product Principles

1. Honest status: submission is not delivery, and the UI says so.
2. Errors are specific and safe: explain what went wrong without exposing credentials.
3. Legible to a grader in seconds: the workflow (number, message, send, result) reads at a glance.
4. Nothing is lost: every attempt, including failures, is recorded in History.
