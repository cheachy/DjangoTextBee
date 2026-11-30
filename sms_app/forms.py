import re

from django import forms

from .models import Contact

MAX_MESSAGE_LENGTH = 918  # 6 concatenated SMS parts (6 x 153 GSM-7 characters)

# Characters allowed in the basic GSM-7 alphabet (plus the extension table).
GSM7_CHARS = set(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞÆæßÉ !\"#¤%&'()*+,-./0123456789:;<=>?"
    "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
GSM7_EXT = set('^{}\\[~]|€')


def is_gsm7(text):
    """True if the text fits the basic SMS alphabet (no emoji / special characters)."""
    return all(c in GSM7_CHARS or c in GSM7_EXT for c in text)


def count_segments(text):
    """Return how many SMS parts a message will be split into."""
    if not text:
        return 0
    if is_gsm7(text):
        length = sum(2 if c in GSM7_EXT else 1 for c in text)
        single, multi = 160, 153
    else:  # emoji / special characters force UCS-2 encoding
        length = len(text.encode('utf-16-le')) // 2
        single, multi = 70, 67
    return 1 if length <= single else -(-length // multi)


def normalize_phone(raw):
    """Convert Philippine mobile formats to +639XXXXXXXXX.

    Accepts 09171234567, 9171234567, 639171234567, +63 917 123 4567, etc.
    Raises forms.ValidationError for anything else.
    """
    raw = (raw or '').strip()
    if not raw:
        raise forms.ValidationError('Please enter the recipient\'s phone number.')
    if re.search(r'[A-Za-z]', raw):
        raise forms.ValidationError('Phone numbers cannot contain letters.')

    digits = re.sub(r'[\s\-().]', '', raw)
    if not re.fullmatch(r'\+?\d+', digits):
        raise forms.ValidationError('Use digits only, e.g. 09171234567 or +639171234567.')
    digits = digits.lstrip('+')

    if digits.startswith('09') and len(digits) == 11:
        digits = '63' + digits[1:]
    elif digits.startswith('9') and len(digits) == 10:
        digits = '63' + digits

    if not re.fullmatch(r'639\d{9}', digits):
        raise forms.ValidationError(
            'Enter a valid Philippine mobile number, e.g. 09171234567 or +639171234567.'
        )
    return '+' + digits


class SMSForm(forms.Form):
    recipient = forms.CharField(
        label='Recipient phone number',
        max_length=20,
        required=False,  # we give our own friendlier "missing" message in clean_recipient
        widget=forms.TextInput(attrs={
            'placeholder': '09171234567',
            'inputmode': 'tel',
            'autocomplete': 'tel',
        }),
    )
    message = forms.CharField(
        label='Message',
        required=False,
        widget=forms.Textarea(attrs={
            'rows': 6,
            'placeholder': 'Type your message…',
            'maxlength': MAX_MESSAGE_LENGTH,
        }),
    )

    def clean_recipient(self):
        return normalize_phone(self.cleaned_data.get('recipient'))

    def clean_message(self):
        message = (self.cleaned_data.get('message') or '').strip()
        if not message:
            raise forms.ValidationError('The message cannot be empty.')
        if len(message) > MAX_MESSAGE_LENGTH:
            raise forms.ValidationError(
                f'The message is too long ({len(message)} characters). '
                f'The limit is {MAX_MESSAGE_LENGTH}.'
            )
        return message


class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'phone']
        widgets = {
            'name': forms.TextInput(attrs={'placeholder': 'Juan Dela Cruz'}),
            'phone': forms.TextInput(attrs={'placeholder': '09171234567', 'inputmode': 'tel'}),
        }

    def clean_name(self):
        name = self.cleaned_data['name'].strip()
        if not name:
            raise forms.ValidationError('Please enter a name.')
        return name

    def clean_phone(self):
        phone = normalize_phone(self.cleaned_data.get('phone'))
        if Contact.objects.filter(phone=phone).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('A contact with this number already exists.')
        return phone
