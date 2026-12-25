"""Checks an uploaded floor map (SVG) before it is saved.

The React site puts the SVG directly into the page so that each shop can be clicked.
A script hidden in an SVG would then run in visitors' browsers (XSS). So we reject
any SVG that contains active content, instead of trying to clean it.
"""

from defusedxml import ElementTree as SafeET
from django.core.exceptions import ValidationError

MAX_SVG_BYTES = 2 * 1024 * 1024  # 2 MB is plenty for a floor plan

FORBIDDEN_TAGS = {'script', 'foreignobject', 'iframe', 'object', 'embed', 'use', 'animate', 'set'}
URL_ATTRIBUTES = {'href', '{http://www.w3.org/1999/xlink}href'}


def _local_name(tag):
    """'{namespace}rect' -> 'rect' (lowercase)."""
    return tag.split('}', 1)[-1].lower()


def element_ids(file):
    """Every id in an SVG that already passed validate_svg."""
    file.seek(0)
    root = SafeET.fromstring(file.read())
    file.seek(0)
    return {element.get('id') for element in root.iter() if element.get('id')}


def validate_svg(file):
    """Raise ValidationError if the file is not a safe SVG."""
    if file.size > MAX_SVG_BYTES:
        raise ValidationError('The SVG file is larger than 2 MB.')

    file.seek(0)
    content = file.read()
    file.seek(0)

    try:
        root = SafeET.fromstring(content)  # defusedxml refuses entity tricks
    except Exception as error:  # noqa: BLE001 - any parse problem means "not a valid SVG"
        raise ValidationError(f'This file is not valid XML/SVG: {error}')

    if _local_name(root.tag) != 'svg':
        raise ValidationError('The root element must be <svg>.')

    for element in root.iter():
        name = _local_name(element.tag)
        if name in FORBIDDEN_TAGS:
            raise ValidationError(f'The SVG contains a forbidden element: <{name}>.')
        for attr, value in element.attrib.items():
            attr_name = attr.lower()
            if attr_name.startswith('on'):
                raise ValidationError(f'The SVG contains an event handler attribute: {attr}.')
            if attr in URL_ATTRIBUTES and value.strip().lower() and not value.strip().startswith('#'):
                raise ValidationError('The SVG may link only to elements inside itself (href="#id").')
            if 'javascript' in value.lower():
                raise ValidationError('The SVG contains a javascript: value.')
