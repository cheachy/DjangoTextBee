from django.contrib import messages
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import textbee
from .errors import SMSError
from .forms import MAX_MESSAGE_LENGTH, ContactForm, SMSForm, count_segments
from .models import Contact, Message


def compose(request):
    """Show the SMS form (GET) and send the SMS through TextBee (POST)."""
    if request.method == 'POST':
        form = SMSForm(request.POST)
        if form.is_valid():
            recipient = form.cleaned_data['recipient']
            body = form.cleaned_data['message']
            record = Message(recipient=recipient, body=body, segments=count_segments(body), provider='TextBee')
            try:
                result = textbee.send_sms(recipient, body)
            except SMSError as exc:
                record.status = Message.Status.NOT_SUBMITTED
                record.error = exc.user_message[:255]
                record.save()
                messages.error(request, f'Not sent. {exc.user_message}')
                return render(request, 'sms_app/compose.html', _compose_context(form))

            record.status = Message.Status.SUBMITTED
            record.provider_message_id = result.message_id
            record.save()
            messages.success(
                request,
                f'Message to {recipient} was submitted to TextBee. '
                "Delivery is not confirmed yet. Check that it arrived on the recipient's phone.",
            )
            return redirect('sms_app:compose')  # Post/Redirect/Get: avoids double-sending on refresh
    else:
        initial = {}
        contact_id = request.GET.get('contact')
        if contact_id and contact_id.isdigit():
            contact = Contact.objects.filter(pk=contact_id).first()
            if contact:
                initial['recipient'] = contact.phone
        form = SMSForm(initial=initial)

    return render(request, 'sms_app/compose.html', _compose_context(form))


def _compose_context(form):
    return {
        'form': form,
        'contacts': Contact.objects.all(),
        'recent': Message.objects.all()[:5],
        'max_length': MAX_MESSAGE_LENGTH,
    }


def history(request):
    """Dashboard + full history of sending attempts."""
    qs = Message.objects.all()
    status_filter = request.GET.get('status', '')
    if status_filter in Message.Status.values:
        qs = qs.filter(status=status_filter)

    stats = Message.objects.aggregate(
        total=Count('id'),
        submitted=Count('id', filter=Q(status=Message.Status.SUBMITTED)),
        failed=Count('id', filter=Q(status=Message.Status.NOT_SUBMITTED)),
    )
    return render(request, 'sms_app/history.html', {
        'messages_list': qs[:200],
        'stats': stats,
        'status_choices': Message.Status.choices,
        'status_filter': status_filter,
    })


def contacts(request):
    """List and add contacts."""
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            contact = form.save()
            messages.success(request, f'Saved {contact.name}.')
            return redirect('sms_app:contacts')
    else:
        form = ContactForm()

    edit_contact_obj = None
    edit_form = None
    edit_pk = request.GET.get('edit')
    if edit_pk and edit_pk.isdigit():
        edit_contact_obj = Contact.objects.filter(pk=edit_pk).first()
        if edit_contact_obj:
            edit_form = ContactForm(instance=edit_contact_obj)

    return render(request, 'sms_app/contacts.html', {
        'form': form,
        'contacts': Contact.objects.all(),
        'edit_contact': edit_contact_obj,
        'edit_form': edit_form,
    })


def edit_contact(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    if request.method == 'POST':
        form = ContactForm(request.POST, instance=contact)
        if form.is_valid():
            form.save()
            messages.success(request, f'Updated {contact.name}.')
            return redirect('sms_app:contacts')
        all_contacts = Contact.objects.all()
        return render(request, 'sms_app/contacts.html', {
            'form': ContactForm(),
            'edit_form': form,
            'edit_contact': contact,
            'contacts': all_contacts,
        })
    return redirect('sms_app:contacts')


@require_POST
def delete_contact(request, pk):
    contact = get_object_or_404(Contact, pk=pk)
    contact.delete()
    messages.info(request, f'Deleted {contact.name}.')
    return redirect('sms_app:contacts')
