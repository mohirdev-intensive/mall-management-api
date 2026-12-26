"""The second sign-in step of /admin/ and /tenant/: a code from an authenticator app (TOTP).

The first time, the page shows a QR code to add the account to the app; a correct code confirms it.
After that only the code is asked. A lost phone: the superuser deletes the person's device in
/admin/, or `python manage.py reset_2fa <username>`, and the next login shows a new QR code.
"""

from base64 import b32encode

import qrcode
from django.contrib.auth import logout
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect
from django.template.response import TemplateResponse
from django.utils.http import url_has_allowed_host_and_scheme
from django.utils.safestring import mark_safe
from django_otp import login as otp_login
from django_otp.plugins.otp_totp.models import TOTPDevice
from qrcode.image.svg import SvgPathImage


def leave_two_factor(site, request):
    """Sign out from the code page: without the phone the person could not switch accounts."""
    if request.method != 'POST':
        return HttpResponseNotAllowed(['POST'])
    logout(request)
    return redirect(f'{site.name}:login')


def two_factor(site, request):
    index = f'{request.path.rsplit("2fa/", 1)[0]}'
    target = request.POST.get('next') or request.GET.get('next') or index
    if not url_has_allowed_host_and_scheme(target, {request.get_host()}, require_https=request.is_secure()):
        target = index
    if not site.role_allows(request.user):
        return redirect(f'{site.name}:login')
    if request.user.is_verified():
        return redirect(target)

    device = TOTPDevice.objects.filter(user=request.user, confirmed=True).first()
    enrolling = device is None
    if enrolling:
        device = (TOTPDevice.objects.filter(user=request.user).first()
                  or TOTPDevice.objects.create(user=request.user, name='default', confirmed=False))

    error = ''
    if request.method == 'POST':
        allowed, _ = device.verify_is_allowed()  # django-otp slows down repeated wrong codes
        if allowed and device.verify_token(request.POST.get('code', '').replace(' ', '')):
            if enrolling:
                device.confirmed = True
                device.save(update_fields=['confirmed'])
            otp_login(request, device)
            return redirect(target)
        error = ('Kod xato. Ilovadagi yangi kodni kiriting.' if allowed
                 else 'Juda ko‘p urinish. Biroz kutib, qayta urinib ko‘ring.')

    context = {**site.each_context(request), 'title': 'Ikki bosqichli kirish', 'error': error,
               'next': target, 'enrolling': enrolling, 'has_permission': False}
    if enrolling:
        svg = qrcode.make(device.config_url, image_factory=SvgPathImage, box_size=8)
        context['qr'] = mark_safe(svg.to_string().decode())  # built here from our own data
        context['secret'] = b32encode(device.bin_key).decode()
    return TemplateResponse(request, 'core/two_factor.html', context)
