# SPDX-License-Identifier: GPL-3.0-or-later
"""Inline QSS caching must preserve theme and runtime style semantics."""
from unittest.mock import patch

import pytest

from spikeling_gui.appearance.theme_manager import (
    FACTORY_PALETTE, WidgetRetheme, _SOURCE_PROPERTY, _OUTPUT_PROPERTY,
)


class FakeWidget:
    def __init__(self, stylesheet=""):
        self.qss = stylesheet
        self.properties = {}
        self.property_writes = []
        self.style_writes = []

    def property(self, name):
        return self.properties.get(name)

    def setProperty(self, name, value):
        self.property_writes.append((name, value))
        self.properties[name] = value

    def styleSheet(self):
        return self.qss

    def setStyleSheet(self, value):
        self.style_writes.append(value)
        self.qss = value


@pytest.fixture(autouse=True)
def artwork():
    with patch("spikeling_gui.appearance.theme_manager.apply_artwork") as mocked:
        yield mocked


def rethemer(colour="#AABBCC", light=False):
    return WidgetRetheme(FACTORY_PALETTE, {(1, 2, 3): colour}, light_artwork=light)


QSS = "QLabel { color: rgb(1, 2, 3); }"


def test_empty_untracked_widget_still_receives_artwork(artwork):
    widget = FakeWidget()
    r = rethemer(light=True)
    with patch.object(r, "substitute", wraps=r.substitute) as substitute:
        r.apply_to_widget(widget)
        substitute.assert_not_called()
    artwork.assert_called_once_with(widget, True)
    assert widget.property_writes == []
    assert widget.style_writes == []


def test_identical_source_transformed_once_but_each_widget_styled(artwork):
    r = rethemer()
    first, second = FakeWidget(QSS), FakeWidget(QSS)
    with patch.object(r, "substitute", wraps=r.substitute) as substitute:
        r.apply_to_widget(first)
        r.apply_to_widget(second)
        substitute.assert_called_once_with(QSS)
    for widget in (first, second):
        assert widget.qss == "QLabel { color: rgb(170, 187, 204); }"
        assert widget.properties[_SOURCE_PROPERTY] == QSS
        assert widget.properties[_OUTPUT_PROPERTY] == widget.qss
        assert len(widget.style_writes) == 1
    assert artwork.call_count == 2


def test_cache_does_not_cross_palette_or_artwork_mode():
    widget = FakeWidget(QSS)
    r = rethemer()
    r.apply_to_widget(widget)
    other = rethemer("#112233", light=True)
    other.apply_to_widget(widget)
    assert widget.qss == "QLabel { color: rgb(17, 34, 51); }"
    assert widget.properties[_SOURCE_PROPERTY] == QSS


def test_runtime_replacement_is_recached():
    widget = FakeWidget(QSS)
    r = rethemer()
    r.apply_to_widget(widget)
    replacement = "QPushButton { background: #010203; }"
    widget.setStyleSheet(replacement)
    r.apply_to_widget(widget)
    assert widget.properties[_SOURCE_PROPERTY] == replacement
    assert widget.qss == "QPushButton { background: #AABBCC; }"
    rethemer("#112233").apply_to_widget(widget)
    assert widget.qss == "QPushButton { background: #112233; }"


def test_runtime_clear_does_not_restore_previous_source():
    widget = FakeWidget(QSS)
    rethemer().apply_to_widget(widget)
    widget.setStyleSheet("")
    rethemer().apply_to_widget(widget)
    assert widget.properties[_SOURCE_PROPERTY] == ""
    assert widget.properties[_OUTPUT_PROPERTY] == ""
    rethemer("#112233").apply_to_widget(widget)
    assert widget.qss == ""


def test_initially_empty_widget_can_receive_runtime_style():
    widget = FakeWidget()
    r = rethemer()
    r.apply_to_widget(widget)
    widget.setStyleSheet(QSS)
    r.apply_to_widget(widget)
    assert widget.properties[_SOURCE_PROPERTY] == QSS
    assert widget.qss == "QLabel { color: rgb(170, 187, 204); }"


def test_unchanged_output_does_not_write_properties_or_styles_again():
    widget = FakeWidget(QSS)
    rethemer().apply_to_widget(widget)
    widget.property_writes.clear()
    widget.style_writes.clear()
    rethemer().apply_to_widget(widget)
    assert widget.property_writes == []
    assert widget.style_writes == []


def test_alpha_and_artwork_substitution_remain_mode_specific():
    sheet = "QLabel { color: rgba(1, 2, 3, 0.4); image: url(icon); }"
    widget = FakeWidget(sheet)
    with patch("spikeling_gui.appearance.theme_manager.substitute_artwork",
               side_effect=lambda text, light: text.replace("url(icon)",
                   "url(light)" if light else "url(dark)")):
        rethemer().apply_to_widget(widget)
        assert "rgba(170, 187, 204, 0.4)" in widget.qss
        assert "url(dark)" in widget.qss
        rethemer(light=True).apply_to_widget(widget)
        assert "url(light)" in widget.qss
        assert widget.properties[_SOURCE_PROPERTY] == sheet


def test_real_qwidget_property_and_style_round_trip(artwork):
    from PySide6.QtWidgets import QApplication, QLabel

    app = QApplication.instance() or QApplication([])
    widget = QLabel()
    try:
        widget.setStyleSheet(QSS)
        rethemer().apply_to_widget(widget)
        assert widget.property(_SOURCE_PROPERTY) == QSS
        assert widget.styleSheet() == "QLabel { color: rgb(170, 187, 204); }"
        rethemer("#112233", light=True).apply_to_widget(widget)
        assert widget.styleSheet() == "QLabel { color: rgb(17, 34, 51); }"
        widget.setStyleSheet("")
        rethemer().apply_to_widget(widget)
        assert widget.styleSheet() == ""
        assert widget.property(_OUTPUT_PROPERTY) == ""
    finally:
        widget.close()
