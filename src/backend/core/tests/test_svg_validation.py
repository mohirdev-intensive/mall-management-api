from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import SimpleTestCase

from core.svg_validation import validate_svg


def svg_file(body, name='map.svg'):
    return SimpleUploadedFile(name, body.encode('utf-8'), content_type='image/svg+xml')


SAFE = ('<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100">'
        '<rect id="shop-01" x="0" y="0" width="10" height="10"/></svg>')


class SvgValidationTests(SimpleTestCase):
    """The floor map is shown inside the page, so active content must be rejected."""

    def test_plain_floor_plan_is_accepted(self):
        validate_svg(svg_file(SAFE))  # does not raise

    def test_script_element_is_rejected(self):
        bad = SAFE.replace('</svg>', '<script>alert(1)</script></svg>')
        with self.assertRaises(ValidationError):
            validate_svg(svg_file(bad))

    def test_event_handler_is_rejected(self):
        bad = SAFE.replace('<rect ', '<rect onclick="steal()" ')
        with self.assertRaises(ValidationError):
            validate_svg(svg_file(bad))

    def test_javascript_link_is_rejected(self):
        bad = SAFE.replace('</svg>', '<a href="javascript:alert(1)"><rect/></a></svg>')
        with self.assertRaises(ValidationError):
            validate_svg(svg_file(bad))

    def test_external_link_is_rejected(self):
        bad = SAFE.replace('</svg>', '<a href="https://evil.example/x"><rect/></a></svg>')
        with self.assertRaises(ValidationError):
            validate_svg(svg_file(bad))

    def test_foreign_object_is_rejected(self):
        bad = SAFE.replace('</svg>', '<foreignObject><div/></foreignObject></svg>')
        with self.assertRaises(ValidationError):
            validate_svg(svg_file(bad))

    def test_entity_bomb_is_rejected(self):
        bomb = ('<?xml version="1.0"?><!DOCTYPE svg [<!ENTITY a "aaaa"><!ENTITY b "&a;&a;&a;&a;">]>'
                '<svg xmlns="http://www.w3.org/2000/svg">&b;</svg>')
        with self.assertRaises(ValidationError):
            validate_svg(svg_file(bomb))

    def test_not_an_svg_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_svg(svg_file('<html><body>hi</body></html>'))

    def test_broken_xml_is_rejected(self):
        with self.assertRaises(ValidationError):
            validate_svg(svg_file('<svg><rect></svg>'))
