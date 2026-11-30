from django.db import models


class Contact(models.Model):
    """A saved recipient (contact management feature)."""

    name = models.CharField(max_length=80)
    phone = models.CharField(max_length=16, unique=True, help_text='Stored in +63 format')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.phone})'


class Message(models.Model):
    """One sending attempt, kept for the history page and dashboard."""

    class Status(models.TextChoices):
        # "Submitted" = the provider accepted the message. It does NOT mean delivered.
        SUBMITTED = 'submitted', 'Submitted'
        NOT_SUBMITTED = 'not_submitted', 'Not submitted'

    recipient = models.CharField(max_length=16)
    body = models.TextField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    provider = models.CharField(max_length=20, blank=True, help_text='The SMS provider used, e.g. TextBee')
    provider_message_id = models.CharField(max_length=64, blank=True)
    error = models.CharField(max_length=255, blank=True)
    segments = models.PositiveSmallIntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.recipient}: {self.get_status_display()}'

    @property
    def contact_name(self):
        contact = Contact.objects.filter(phone=self.recipient).first()
        return contact.name if contact else ''
