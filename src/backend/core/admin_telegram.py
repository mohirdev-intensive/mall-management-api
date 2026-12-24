"""The page where a tenant or a mall admin links their own Telegram (/tenant/telegram/, /admin/telegram/).

Nobody links it for somebody else: the link is made in the person's own session, the bot answers
that Telegram account with a code, and the code is typed back into the same session.
"""

from django.conf import settings
from django.contrib import messages
from django.shortcuts import redirect
from django.template.response import TemplateResponse

from .telegram import create_link_code, link_staff, unlink


def link_telegram(site, request):
    link_url = None
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'link':
            if settings.TELEGRAM_BOT_USERNAME:
                link_url = f'https://t.me/{settings.TELEGRAM_BOT_USERNAME}?start={create_link_code(request.user).code}'
            else:
                messages.error(request, 'Telegram bot hali sozlanmagan.')
        elif action == 'verify':
            if link_staff(request.user, request.POST.get('code', '')):
                messages.success(request, 'Telegram bog‘landi.')
                return redirect(request.path)
            messages.error(request, 'Kod xato yoki muddati o‘tgan.')
        elif action == 'unlink':
            unlink(request.user)
            return redirect(request.path)
    context = {**site.each_context(request), 'title': 'Telegram', 'link_url': link_url,
               'linked': request.user.telegram_id is not None}
    return TemplateResponse(request, 'core/link_telegram.html', context)
