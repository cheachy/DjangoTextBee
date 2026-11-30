// Character counter, SMS-part cells, live preview, contact picker and double-send protection.
(function () {
  const form = document.getElementById('sms-form');
  const phone = document.getElementById('id_recipient');
  const text = document.getElementById('id_message');
  const counter = document.getElementById('counter');
  const countChars = document.getElementById('count-chars');
  const countParts = document.getElementById('count-parts');
  const cells = document.querySelectorAll('#parts-cells i');
  const previewTo = document.getElementById('preview-to');
  const previewBody = document.getElementById('preview-body');
  const picker = document.getElementById('contact-picker');
  const sendBtn = document.getElementById('send-btn');
  if (!form || !text) return;

  const max = parseInt(text.getAttribute('maxlength'), 10) || 918;
  const GSM7 = "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?" +
    "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà";
  const GSM7_EXT = "^{}\\[~]|€";

  // Same rules as count_segments() in forms.py
  function segments(value) {
    if (!value) return { parts: 0, unicode: false };
    const chars = Array.from(value);
    const isGsm = chars.every(c => GSM7.includes(c) || GSM7_EXT.includes(c));
    let length, single, multi;
    if (isGsm) {
      length = chars.reduce((n, c) => n + (GSM7_EXT.includes(c) ? 2 : 1), 0);
      single = 160; multi = 153;
    } else {
      length = value.length; // UTF-16 code units, like the server
      single = 70; multi = 67;
    }
    return { parts: length <= single ? 1 : Math.ceil(length / multi), unicode: !isGsm };
  }

  function update() {
    const value = text.value;
    const s = segments(value);
    countChars.textContent = `${value.length} / ${max} characters`;
    countParts.textContent = `${s.parts} SMS part${s.parts === 1 ? '' : 's'}` +
      (s.unicode ? ' · special characters' : '');
    countParts.classList.toggle('unicode', s.unicode);
    cells.forEach((cell, i) => cell.classList.toggle('on', i < s.parts));
    counter.classList.toggle('over', s.parts > 1);

    if (value.trim()) {
      previewBody.textContent = value;
    } else {
      previewBody.innerHTML = '<span class="muted">Your message will appear here.</span>';
    }
    previewTo.textContent = phone.value.trim() || '—';
  }

  text.addEventListener('input', update);
  phone.addEventListener('input', update);
  if (picker) {
    picker.addEventListener('change', () => {
      if (picker.value) { phone.value = picker.value; update(); text.focus(); }
    });
  }
  // Prevent double-submits while the request is in flight.
  form.addEventListener('submit', () => {
    sendBtn.disabled = true;
    const label = sendBtn.querySelector('span');
    if (label) label.textContent = 'Sending…';
  });
  update();
})();
