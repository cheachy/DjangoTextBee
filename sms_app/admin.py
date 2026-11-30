from django.contrib import admin

from .models import Contact, Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'status', 'segments', 'created_at')
    list_filter = ('status',)
    search_fields = ('recipient', 'body')


@admin.register(Contact)
class ContactAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'created_at')
    search_fields = ('name', 'phone')
