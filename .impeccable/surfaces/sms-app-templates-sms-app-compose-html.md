---
version: 1
slug: "sms-app-templates-sms-app-compose-html"
primary_target: "sms_app/templates/sms_app/compose.html"
related_targets: ["sms_app/templates/sms_app/base.html","sms_app/templates/sms_app/history.html","sms_app/templates/sms_app/contacts.html"]
---

Scope: TextDash app UI (Send SMS, History, Contacts, shared base). Mode: Operate.
Audience: IT 120 instructor and demo-video viewers; group members sending test SMS. Task: enter number, write message, send, read honest result; review history; manage contacts.
Constraints: keep form field names, compose.js element ids, CSRF, test-asserted copy; white/light UI (user brief); Google Fonts allowed.

## Direction contract

THESIS: Each SMS is posted like airmail: addressed, stamped, postmarked. Refuses the default chat-bubble clone and the grey admin dashboard.

OWN-WORLD: White envelope stock on a cool off-white ground (#f6f7fb). Airmail chevron rule in red #d62839 and navy #1d2f6f (with blue #4361ee) only on the top edge of the shell and envelope cards. Navy ink for text and primary buttons. Bricolage Grotesque display, Atkinson Hyperlegible body. Status as postal marks: green "Submitted" and red "Not submitted" as stamp-like outlined labels.

STORY: The grader sees one addressed envelope (To, Message, Post), sends it, and gets a postmarked confirmation that it was submitted (not delivered). History reads as a mail log; contacts as an address book.

FIRST VIEWPORT: Chevron strip 10px at top; white bar with TextDash wordmark and Send SMS / History / Contacts nav. Left: envelope card with "Send an SMS" heading, To field, Message textarea with counter readout, navy "Send SMS" pill. A round red postmark at the card's top right showing today's date. Right column: preview card (letter-style), then recent mail list with status labels.

FORM: Airmail Letter, IMPECCABLE'S PICK (position 1 on my ordered list). seed:ad921bcf76e8fe75. Signature move: the postmark, dated live, which stamps the success alert after sending.

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
