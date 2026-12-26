"""Checks for uploaded videos and video links."""

from urllib.parse import urlsplit

from django.core.exceptions import ValidationError

MAX_VIDEO_MB = 50
VIDEO_HOSTS = {'youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be', 'instagram.com', 'www.instagram.com'}


def validate_video_file(file):
    """MP4 only, by name and by content, and not too large."""
    if getattr(file, '_committed', False):
        return  # already stored and checked; saving a form again must not depend on the disk
    if not file.name.lower().endswith('.mp4'):
        raise ValidationError('Upload an MP4 file.')
    if file.size > MAX_VIDEO_MB * 1024 * 1024:
        raise ValidationError(f'The video is larger than {MAX_VIDEO_MB} MB.')
    position = file.tell()
    file.seek(0)
    head = file.read(12)
    file.seek(position)
    if head[4:8] != b'ftyp':  # every MP4 file starts with an "ftyp" box
        raise ValidationError('This is not an MP4 video.')


def validate_video_url(value):
    """Links are opened by visitors, so only https YouTube and Instagram pass."""
    parts = urlsplit(value)
    if parts.scheme != 'https' or parts.netloc.lower() not in VIDEO_HOSTS:
        raise ValidationError('Give an https YouTube or Instagram link.')


MAX_COVER_MB = 5
INSTAGRAM_HOSTS = {'instagram.com', 'www.instagram.com'}


def validate_cover_size(file):
    if not getattr(file, '_committed', False) and file.size > MAX_COVER_MB * 1024 * 1024:
        raise ValidationError(f'The cover is larger than {MAX_COVER_MB} MB.')


MAX_IMAGE_MB = 5


def validate_image_size(file):
    if not getattr(file, '_committed', False) and file.size > MAX_IMAGE_MB * 1024 * 1024:
        raise ValidationError(f'The image is larger than {MAX_IMAGE_MB} MB.')


def validate_instagram_url(value):
    """The shop owner types the link and visitors open it, so only https Instagram passes."""
    parts = urlsplit(value)
    if parts.scheme != 'https' or parts.netloc.lower() not in INSTAGRAM_HOSTS:
        raise ValidationError('Give an https Instagram link.')
