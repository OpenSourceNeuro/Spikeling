# SPDX-License-Identifier: GPL-3.0-or-later
"""Startup-only progress reporting must preserve inline theme traversal."""
from types import SimpleNamespace
from unittest.mock import Mock, call

from spikeling_gui.appearance.theme_manager import ThemeManager, WidgetRetheme


def test_reports_batches_and_last_widget_in_original_order():
    root = Mock()
    children = [object() for _ in range(64)]
    root.findChildren.return_value = children
    retheme = SimpleNamespace(apply_to_widget=Mock())
    progress = Mock()
    WidgetRetheme.apply_to_tree(retheme, root, progress=progress)
    assert retheme.apply_to_widget.call_args_list == [call(w) for w in [root] + children]
    assert progress.call_args_list == [call(32, 65), call(64, 65), call(65, 65)]


def test_only_main_window_reports_progress():
    main, auxiliary = object(), object()
    retheme = Mock()
    manager = SimpleNamespace(_windows=[main, auxiliary], _main_window=main,
                              _widget_retheme=lambda: retheme)
    progress = Mock()
    ThemeManager._restyle_window_widgets(manager, progress)
    assert retheme.apply_to_tree.call_args_list == [call(main, progress=progress), call(auxiliary)]
    retheme.reset_mock()
    ThemeManager._restyle_window_widgets(manager)
    assert retheme.apply_to_tree.call_args_list == [call(main), call(auxiliary)]
