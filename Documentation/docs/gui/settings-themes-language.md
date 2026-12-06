# Settings (theme, language)

User preferences, semantic themes, artwork, localisation and tutorial integration.
This developer reference describes the implementation, not a new visual design.
The [GUI overview](index.md) and [feature reference](features.md) describe the application structure.

## Settings storage

The desktop application separates non-experimental preferences from experiment inputs and recordings.
Both `ThemeManager` and `preference_store()` use `QSettings(IniFormat, UserScope, "Spikeling", "SpikelingGUI")`.
The actual settings file location depends on the platform and Qt environment; use `QSettings.fileName()` to inspect it instead of assuming a fixed path or editing a registry key.

| Key | Stored value | Factory default |
| --- | --- | --- |
| `appearance/theme` | JSON object containing `mode`, `colours`, `trace_width`, `show_grid` | Dark preset, width 1.5, grid enabled |
| `general/language` | Language identifier | `en` |

`appearance/theme` is a JSON string inside the INI settings, not a separate theme file.
Colour keys are stable semantic identifiers. Unknown keys are ignored; missing or invalid colours fall back role by role to the selected preset or fallback state.
The mode is validated, the trace width is bounded, and a non-Boolean grid value falls back to the default.
An absent or invalid theme payload falls back to the dark preset. Startup loads the stored active theme before painting the UI.

The `SettingsPage` also displays the portable recordings directory using the shared recording folder control. It does not redirect an active recording. The data directory is resolved by `paths.py`, independently of the QSettings store; see [installation](install.md) and [recording and export](../user-guide/recording-and-export.md).

Apply saves the selected language and then calls `ThemeManager.apply_and_save()`. Language translators are prepared before changing preferences. If theme persistence fails, the page attempts to restore the previous language preference. This is not a transactional commit of both settings keys, and an unsuccessful rollback or repaint is not a verified recovery path.

## Themes

### Semantic roles and legacy palette

The module-level `theme_manager` singleton is the appearance authority. `ThemeRole` describes a stable key, display label, section, optional legacy palette index, optional live curve targets and whether the role follows the common trace width.
The source declares 29 editable roles in five sections. The two built-in presets are `dark` and `light`; editing a colour stages `custom` mode.

| Section | Roles |
| --- | --- |
| Interface (5) | `window_background`, `panel_background`, `surface`, `text_primary`, `text_muted` |
| Neuron interface & emulator (7) | `neuron_vm`, `neuron_stimulus`, `neuron_current`, `neuron_syn1_vm`, `neuron_syn1_input`, `neuron_syn2_vm`, `neuron_syn2_input` |
| Imaging (10) | `imaging_fluo1`–`3`, `imaging_calcium1`–`3`, `imaging_vm1`–`3`, `imaging_stimulus` |
| Extracellular tetrode (5) | `extra_ch1`–`4`, `extra_threshold` |
| Data analysis (2) | `analysis_spike_rate`, `analysis_loop` |

The role table and both presets are checked for consistency at import. `build_palette()` expands them into 21 indexed RGB entries for the existing `DarkSolarized` consumers. Derived intermediate greys, toggle-knob contrast and disabled surfaces follow the active colours; slot 17 retains the OSH logo colour. The historical name `DarkSolarized` does not mean that its live contents are always dark: the list is replaced in place on theme activation so existing imports retain the same list object.

The hardware and emulator use the same seven neuronal signal colours. Analysis curves reuse those roles where the signal identity is equivalent. Imaging and extracellular contacts have independent roles, so editing one signal does not necessarily change another signal that originally shared its RGB value.

| Role | Dark | Light |
| --- | --- | --- |
| `window_background` | `#001E26` | `#FDF6E3` |
| `panel_background` | `#002B36` | `#EEE8D5` |
| `surface` | `#073642` | `#DDD6C1` |
| `text_primary` | `#BECDCD` | `#073642` |
| `text_muted` | `#586E75` | `#8A9A9A` |
| `neuron_vm` | `#DC322F` | `#C32C29` |
| `neuron_stimulus` | `#268BD2` | `#1C6FA8` |
| `neuron_current` | `#859900` | `#6B7A00` |
| `neuron_syn1_vm` | `#CB4B16` | `#B5410F` |
| `neuron_syn1_input` | `#2AA198` | `#1E8880` |
| `neuron_syn2_vm` | `#B58900` | `#9B7600` |
| `neuron_syn2_input` | `#D33682` | `#B82E6F` |

The complete role definitions and preset values remain authoritative in `theme_manager.py`.

### Staged appearance and repaint lifecycle

`ThemeState` holds the mode, colours, width and grid preference. The manager owns separate active and pending copies. Settings controls edit the pending copy; the small `TracePreview` uses those values without repainting the experiment pages.

```mermaid
flowchart TD
  A[Saved preferences] --> B[Active ThemeState]
  B --> C[Pending ThemeState]
  D[Settings controls] --> C
  C --> E[Local trace preview]
  C --> F[Apply and save]
  F --> A
  F --> B
  B --> G[Palette, QSS and QPalette]
  B --> H[Artwork, plots and toggles]
  B --> I[Revert pending edits]
  I --> C
```

- **Dark / Light:** stage the corresponding colours while preserving pending width and grid choices.
- **Custom colour:** validate the colour and stage custom mode.
- **Apply:** persist the candidate, check the QSettings status, promote to active, repaint and notify listeners.
- **Revert:** discard pending appearance and language changes without a new global repaint.
- **Restore defaults:** stage dark appearance, default width and grid, and English. Apply is still required; the data destination is unchanged.

The width control spans 0.5–6.0 pixels in 0.5-pixel increments, default 1.5. The global grid preference is applied to registered plot widgets. Repaint updates the Qt application stylesheet and palette, tooltip appearance, registered widget trees, plot backgrounds, axes, traces and animated switches; it emits `themeChanged` afterward. `pendingChanged` updates the settings editor and preview.

### Inline styles and artwork

`WidgetRetheme` maps known factory RGB/RGBA and six-digit hex literals to the active palette. Alpha components are retained. The dynamic properties `_theme_source_qss` and `_theme_output_qss` preserve the source style and detect runtime replacements (e.g. recording controls). Repeated repaints normally derive from the original source rather than repeatedly transforming the previous result.

`artwork.py` maintains `MAIN_ARTWORK`, a map of widget names to base PNG filenames, and the `_theme_artwork` property. `artwork_path()` tries a `_light` variant in light mode, then the base image; for each name, it checks Qt resources before bundled loose files. Custom mode selects the light variant if the panel colour is not dark according to Qt HSL lightness. `set_widget_artwork()` updates both the semantic filename and the displayed icon/pixmap. It should be used for dynamic LED, buzzer and menu icons rather than constructing an untracked `QIcon` directly.

For new artwork, retain the base filename, provide a matching `_light` variant where needed, update resource inputs and regenerate the compiled resources through the existing Qt build workflow. Do not patch generated UI classes solely to change theme behaviour.

### Plot styling contract

Two mechanisms coexist: named live `CurveTarget` attributes for established scopes and semantic tags for dynamically created analysis items. Use `theme_manager.themed_plot()` to construct new traces or `tag_item()` for existing compatible graphics items, and `set_plot_background_role()` for a panel-specific plot canvas.

```python
from spikeling_gui.appearance.theme_manager import theme_manager

curve = theme_manager.themed_plot(plot, time_ms, vm_mv, "neuron_vm", connect="finite")
markers = theme_manager.themed_plot(plot, event_ms, event_vm, "neuron_vm", symbol="o")
theme_manager.set_plot_background_role(plot, "panel_background")
```

This example assumes an existing PyQtGraph plot and matching numerical vectors. Tagged marker-only items retain a missing line pen, avoiding spurious lines between event markers on theme changes. Explicit pen styles can be retained using `tag_item(..., style=...)`; width scales apply to tagged line items. The `extra_threshold` role does not follow the common signal width. These styling methods must not alter sample arrays, event times or acquisition state.

### Reusable controls and dialogs

| Module | Contract |
| --- | --- |
| `widgets/sliders.py` | Styled integer sliders and `SliderBinding`; validates numeric input (including decimal commas), converts display units, schedules application requests (40 ms default interval) and applies the final value on release/commit. Serial commands remain in feature controllers. |
| `widgets/toggle_buttons.py` | `PyToggle`, a painted and animated `QCheckBox`; default transition duration 500 ms. Silent state changes may require explicitly starting the visual transition. |
| `widgets/menu_animation.py` | Animated panel width changes and theme-aware navigation artwork. |
| `widgets/recording.py` | Shared portable destination controls, filename validation, overwrite prompts and recording-button styling. |
| `appearance/dialogs.py` | Shared themed Qt message boxes and overwrite/rename/cancel prompts. |

For programmatic state adoption use the dedicated silent binding APIs, not `set_active()`, which intentionally emits an apply or disable request. Appearance changes and board-state changes are separate concerns; see [Developer notes](developer-notes.md).

### Maintenance and acceptance

The following are source-review observations, not demonstrated GUI failures:

| Area | Limitation / proposed follow-up |
| --- | --- |
| Literal-colour substitution | A single factory RGB value can represent several unrelated purposes; unknown literals are not remapped. Prefer semantic roles for new code. Test custom palettes and repeated dark/light/custom round trips, particularly where runtime QSS contains already-themed values. |
| Plot coverage | Generic plot traversal explicitly finds `pg.PlotWidget`; controllers using `GraphicsLayoutWidget`/nested `PlotItem` axes or their own pens need separate verification. Named targets and tags do not establish that every axis, legend or annotation follows the theme. |
| Artwork contrast | Custom artwork selection uses panel HSL lightness rather than per-widget contrast. Missing light variants fall back to base artwork. Test legibility on actual surfaces. |
| Toggle registration | Reverse mapping from factory colours can be ambiguous for controls constructed with nonfactory values; prefer explicit semantic registration in future work. |
| Accessibility | User colours are checked for validity, not minimum contrast or colour-vision distinguishability. Include shape, label and line-style cues where scientifically necessary. |
| Persistence | Theme and language keys are saved separately. Exercise read-only settings, malformed values and failed rollback. |

Proposed regression checklist (not executed during this documentation audit):

| ID | Acceptance criterion |
| --- | --- |
| E1-01 | Clean settings start with dark colours, 1.5-pixel traces and grid enabled. |
| E1-02 | Partial, malformed and obsolete JSON keys restore valid complete role sets. |
| E1-03 | Pending colours, width and grid affect only the preview until Apply; Revert and staged defaults behave as documented. |
| E1-04 | Apply/restart preserves the saved appearance; failed persistence does not silently report successful application. |
| E1-05 | Repeated dark/light/custom changes do not compound QSS substitutions; runtime hover/pressed and recording states remain legible. |
| E1-06 | Hardware and emulator equivalent signal colours match; imaging and extracellular roles remain independently editable. |
| E1-07 | Existing and newly constructed analysis curves, marker-only items and dashed lines retain their rendering semantics. |
| E1-08 | Width/grid changes preserve data, axis units, ranges, selected traces and threshold annotation widths; inspect nested plots too. |
| E1-09 | Light/dark artwork and fallback variants remain visible in navigation, LED/buzzer controls, tooltips and dialogs. |
| E1-10 | Repeated appearance changes during capture do not dispatch experimental commands or change recording destination or sample identity. |
| E1-11 | Slider validation, silent reconciliation and toggle animations remain correct after restyling. |
| E1-12 | Inspect keyboard focus, disabled controls and signal distinguishability at representative display scaling and custom contrast settings. |

### Source reference

Source inspected at [`2cb2c578`](https://github.com/OpenSourceNeuro/Spikeling/tree/2cb2c5789b7daa2375b7c03bb106ea25baf9602f/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui):
[theme manager](https://github.com/OpenSourceNeuro/Spikeling/blob/2cb2c5789b7daa2375b7c03bb106ea25baf9602f/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/appearance/theme_manager.py),
[artwork](https://github.com/OpenSourceNeuro/Spikeling/blob/2cb2c5789b7daa2375b7c03bb106ea25baf9602f/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/appearance/artwork.py),
[settings page](https://github.com/OpenSourceNeuro/Spikeling/blob/2cb2c5789b7daa2375b7c03bb106ea25baf9602f/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/settings/page.py),
[preferences](https://github.com/OpenSourceNeuro/Spikeling/blob/2cb2c5789b7daa2375b7c03bb106ea25baf9602f/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/preferences.py) and
[widgets](https://github.com/OpenSourceNeuro/Spikeling/tree/2cb2c5789b7daa2375b7c03bb106ea25baf9602f/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/widgets).
This source audit does not establish rendered accessibility or runtime appearance acceptance.

## Language support

The language selector supports English (`en`), French (`fr`), Greek (`el`), Italian (`it`), Spanish (`es`), German (`de`), European Portuguese (`pt_PT`) and Tengwar (`tengwar`).
English is the source language; the other options use Qt translation catalogues. Tengwar is a script-transcription option rather than a translation into another natural language.

### Translation resources and coverage

Each non-English option has an editable `translations/spikeling_<code>.ts` XML catalogue and a compiled `translations/spikeling_<code>.qm` runtime catalogue in the GUI source directory.
The following inventory records the published source at `68c805ef` (not a release acceptance report).

| Code | Active TS messages | Marked unfinished | Empty translations |
| --- | ---: | ---: | ---: |
| `fr` | 3439 | 0 | 0 |
| `el` | 3452 | 0 | 0 |
| `it` | 3440 | 0 | 0 |
| `es` | 3440 | 0 | 0 |
| `de` | 3458 | 1931 | 1931 |
| `tengwar` | Not verified | Not verified | Not verified |

The table above records an earlier source audit, not the current coverage. The subsequent G2d native compiler reported 1,585 German, 1,764 European Portuguese, 3,488 Greek, 3,476 Spanish, 3,475 French and 3,476 Italian translations. German had 1,909 untranslated entries ignored by the compiler; Portuguese lacked 1,730 keys relative to the combined inventory. The union is not a definitive active-source inventory. The 63 updater messages and nine recording acknowledgement messages are covered in all six natural languages. General catalogue reconciliation and the nine incremental Tengwar segments are deferred; compilation is not proof of complete coverage or visual correctness.

The historical table excludes obsolete and vanished messages, and counts XML message entries rather than distinct English strings. The German TS at that historical revision has 1527 nonempty finished entries (44.2%); it should be described as partial. The four other inspected natural-language catalogues have no empty or unfinished entries, but their message inventories differ. A completed entry does not prove that the current source is covered, the translation is correct, or its layout is usable. The Tengwar TS exceeded the source retrieval limit during this audit; its TS and QM files and the font are present in the repository tree, but completeness was not assessed. The compiled QM files were not independently decoded or regenerated in that earlier audit.

### Final audit localisation checkpoint

The corrected development source at `54d761e` adds 15
experimental-integrity and recovery messages to each of the
seven non-English catalogues.

| Code | Active TS keys | Finished | Unfinished | Missing from union |
| --- | ---: | ---: | ---: | ---: |
| `fr` | 3490 | 3490 | 0 | 19 |
| `es` | 3491 | 3491 | 0 | 18 |
| `it` | 3491 | 3491 | 0 | 18 |
| `el` | 3503 | 3503 | 0 | 6 |
| `de` | 3509 | 1600 | 1909 | 0 |
| `pt_PT` | 1779 | 1779 | 0 | 1730 |
| `tengwar` | 3479 | 3479 | 0 | 30 |

The combined catalogue inventory contains 3509 keys. It is
not an independently extracted inventory of every currently
reachable GUI message. Coverage of the union must not be
presented as linguistic completeness.

All seven compiled catalogues loaded successfully. All 105
new runtime translation values were checked against their
TS entries, and all previously compiled translations were
preserved.

The final FA9 regression passed 281 tests and 77 subtests.
Four historical standalone tutorial installer tests were
skipped because those external installers were unavailable.

German and European Portuguese remain partial translations.
The new Tengwar increment was reconstructed from 14 validated
Tecendil transcription segments. Structural and placeholder
validation do not replace independent linguistic or visual review.

The correction retains stable recording metadata identifiers
and protocol commands in their original language.

### Runtime language lifecycle

`preferences.py` owns stable language codes, catalogue resolution, availability checks and translator installation. The same INI store described above holds `general/language`.

```mermaid
flowchart TD
    A[Startup: read saved language] --> B[Prepare translators]
    B --> C{Catalogue available?}
    C -->|No| D[English fallback]
    C -->|Yes| E[Install translators]
    D --> F[Construct splash and main window]
    E --> F
    G[Settings: select language] --> H[Stage language code]
    H --> I[Apply: prepare and save preferences]
    I --> J[Replace translators and font fallback]
    J --> K[LanguageChange: refresh existing widgets]
```

- English uses an empty translator tuple. Other natural languages load the application QM and, when available, Qt's `qtbase` catalogue for standard Qt strings. Absence of the latter does not disable the application language.
- Tengwar additionally requires a nonempty application catalogue and a valid font with the expected private-use glyph.
- Startup calls `initialise_language()` before the splash/main UI is built. Missing or unloadable saved catalogues fall back to English; this does not establish that the saved preference was rewritten.
- Settings disables unavailable entries; changing a selection only stages it. Apply prepares the requested translators, writes the language preference and applies the theme. Revert discards unapplied changes; Restore defaults stages English with factory appearance.
- `install_language()` keeps translator objects alive on the application, removes the previous translators, installs the new ones and handles Tengwar font substitution. Qt can deliver multiple language-change events during a switch.
- `MainWindow.changeEvent()` refreshes the static Designer captions and delegates runtime text to the relevant feature controllers, including the open tutorial. These are presentation operations, not a model preset or stimulus dispatch.

### Designer captions and runtime text

`ui/live_translation.py` implements `DesignerText`, which reads the shipped `spikeling_gui/ui/forms/UI_Spikeling.ui` and binds selected static properties, tab captions and tooltips, headers and combo-box item labels to their English source and context. It respects `notr="true"` and excludes editable `QLineEdit` text from ordinary static text bindings. The original form is therefore a runtime resource, not merely a build input.

The refresh compares each widget's current content with its previously rendered text. It replaces that content only if it still matches, preserving controller-owned values such as filenames, progress captions and selected recordings. Controller-owned text must be retranslated by the appropriate feature handler. Item captions are written under `QSignalBlocker`, so language selection must not dispatch another neuron or stimulus command. Use stable item data, model IDs and source codes for logic, not the displayed translation.

| Source of text | Maintenance location |
| --- | --- |
| Main form captions | Designer `.ui` source and appropriate context bindings in `ui/live_translation.py` |
| Static auxiliary forms | Their Designer source and controller retranslation hooks |
| Runtime messages, axis labels, tooltips and captions | Feature controller with `QCoreApplication.translate(context, source)` |
| Global title and version | Shell context, `{version}` substitution and `version.py` |
| Product spelling | `ProductName` context and `localise_product_text()` |
| Shared dialogs and recording controls | Shared translation contexts in the owning modules |
| Lesson text and interactive guidance | Tutorial controllers/catalogue; see the tutorial section in this reference when completed |

Context and optional disambiguation comment are part of the lookup key. Some form strings are deliberately mapped to page-specific contexts (for example `SpikelingShell`, `ImagingSimulation`, `ImagingAnalysis`, `ExtracellularScope`, `NeuronGenerator`, `StimulusGenerator`, `GitHubPage`, `AboutPage` and the electrophysiology analysis context). An automatic extraction of Designer strings alone is not sufficient to maintain these custom context mappings. The generated UI Python is an output, not the authoritative source for editing captions.

Product-name localisation targets visible standalone product words, avoiding many URL, path and identifier patterns. It is not a general-purpose translation of arbitrary file contents. Maintain stable protocol commands, file extensions, CSV headers, metadata keys, units, numerical values, HTML markup, URLs and placeholders (`%1`, `{filename}`, `{version}`) across languages. Translate scientific meaning in context, not word-for-word. Prefer concise, domain-appropriate labels that fit the actual widget; confirm both tooltip meaning and accessibility text. Missing translations normally fall back to the source string.

### Catalogue maintenance workflow

1. Start from the current GUI source, including the editable Designer forms, Python runtime contexts and tutorial text. Identify both new and changed context/source/comment keys.
2. Edit the appropriate TS catalogues; retain placeholders and technical tokens, review obsolete entries, and compare the active source-key sets across languages. `pyside6-lupdate` can assist with extraction, but review the manually scoped contexts and dynamic sources before merging; do not blindly replace the catalogues with a generated inventory.
3. Regenerate affected UI modules/resources from their editable sources if the form or QRC changed (see [installation and development tools](install.md)). Never use generated Python as the only source of a caption change.
4. Compile edited TS catalogues with `pyside6-lrelease` from the GUI development environment. For example, from `Software/GUI - PyQt6-PySide6`:

   ```powershell
   pyside6-lrelease -nounfinished translations/spikeling_de.ts -qm translations/spikeling_de.qm
   ```

5. Review the TS and corresponding QM changes, run localisation tests, inspect live switching and check packaged execution. Do not equate compilation success with translation completeness.

An optional Qt standard catalogue is not a replacement for the application-specific catalogue. The Windows, Linux and macOS PyInstaller specs include the translations directory, main Designer form and resource tree; verify their presence in each actual built distribution. See [packaging](packaging.md).

### Tengwar transcription and font handling

The Tengwar option uses an offline catalogue produced from English source prose with Tecendil in Quenya mode and the Alcarin mapping. This is a transcription into Tolkien's script, not a claim that the English content has been translated into Quenya.

`tools/tengwar_catalogue.py` derives a sorted inventory of active context/source/comment keys from the other TS catalogues. The tool rejects plural sources requiring manual review, exports a transcription plan and separates protected technical tokens from prose. It validates the returned transcription against the current source inventory, original input, expected line structure and formatting; it restores protected tokens and original numerals, then builds TS and QM in temporary staging. The output requires an explicit confirmation of the selected Tecendil mode and font. No external transcription service is contacted during GUI startup or runtime language switching.

From the GUI directory and an activated GUI development environment:

```powershell
$workspace = "$env:TEMP\spikeling-tengwar-transcription"
python tools/tengwar_catalogue.py export $workspace
```

Transcribe `tecendil-quenya-input.txt` in Tecendil using Quenya mode and Alcarin, preserving the exported line order; save the returned plain text as `tecendil-quenya-output.txt` in that workspace. Keep `tengwar-plan.json` and the original input unchanged. Then:

```powershell
python tools/tengwar_catalogue.py build $workspace --confirm-quenya-alcarin
```

Use a new workspace if the source messages have changed. The builder checks the plan against the current catalogues and calls `pyside6-lrelease -nounfinished`; review the resulting TS/QM pair before committing. The tool's checks protect structure and technical notation, not linguistic or orthographic correctness.

`ui/tengwar_font.py` locates `resources/fonts/AlcarinTengwar-Regular.otf`, checks its expected glyph availability and loads it through `QFontDatabase`. It installs font substitutions for GUI families while preserving their Latin fonts, retains the previous substitutions and restores them when leaving Tengwar. Private-use code points need the corresponding font; they are not reliably legible with an arbitrary Unicode font. Test glyph shaping and fallback on all target platforms.

### Existing tests and outstanding localisation work

The source includes `test_settings_neuron_locales.py`, `test_shared_gui_localisation.py`, `test_localisation_completion.py`, `test_german_localisation.py`, `test_tengwar_catalogue.py`, `test_neuron_preset_dispatch.py` and feature-specific localisation tests for the generators, emulator, analysis pages, imaging, extracellular scope, About, GitHub and tutorials. These test representative strings, state-preserving transitions, preset identity, catalogue preparation and font behaviour; they do not prove every string is translated. Tests were inspected, not run in this audit.

Priorities: complete the German and European Portuguese catalogues, reconcile source-key inventories across all languages, review runtime-only strings and formatting, and extend linguistic and visual qualification of Tengwar. In particular, guard against translating a displayed value that doubles as an internal identifier; static-caption equality is a heuristic, not a universal ownership mechanism. Add explicit context coverage and runtime tests when introducing a page. Review text clipping, tooltip contrast and font fallback with each appearance preset and display scale.

| ID | Proposed acceptance criterion |
| --- | --- |
| E2-01 | Each available language can be staged, applied, reverted and restored at startup; unavailable catalogues are disabled or fall back safely. |
| E2-02 | Switch between all language options and back to English while retaining page, tab, selected model and source identity. |
| E2-03 | No serial writes, preset resets or changes to experiment settings are caused by retranslation. |
| E2-04 | Active recordings keep their destination, sample buffers, progress and metadata identifiers; controller-generated captions refresh. |
| E2-05 | Compare the active context/source/comment keys, detect missing, empty and unfinished translations, and validate placeholders and markup. |
| E2-06 | Verify scientific units, polarity, decimal input, protocol commands, CSV schemas, URLs and literal technical identifiers remain valid. |
| E2-07 | Test translated axis labels, legends, menus, dialogs, tooltips and accessible names without replacing plotted data. |
| E2-08 | Inspect long labels, control clipping and readable fonts in dark/light themes at representative display scaling. |
| E2-09 | Check Tengwar transcription plan, protected tokens, numerals and glyph coverage; verify Latin font substitutions are restored when switching away. |
| E2-10 | Validate compiled catalogues, main form and font in the three packaged distributions; simulate a missing catalogue and font. |
| E2-11 | Verify language/theme preference failure and recovery without reporting a successful change when persistence fails. |
| E2-12 | Verify open tutorials and all feature-specific runtime captions update while preserving the current lesson and experimental state. |

### Localisation source reference

Source inspected at [`68c805ef`](https://github.com/OpenSourceNeuro/Spikeling/tree/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6):
[preferences](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/preferences.py),
[live translation](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/ui/live_translation.py),
[main window](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/main_window.py),
[translation catalogues](https://github.com/OpenSourceNeuro/Spikeling/tree/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/translations),
[Tengwar builder](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/tools/tengwar_catalogue.py),
[font integration](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/ui/tengwar_font.py) and
[tests](https://github.com/OpenSourceNeuro/Spikeling/tree/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/tests).

## Guided tutorials

The guided tutorial system provides short, contextual tasks inside the running desktop application. It complements the longer experimental protocols and [Teaching Hub](../teaching-hub/index.md); it is not an experimental automation engine or a formal assessment system. The learner remains responsible for operating the board, changing experimental controls, recording data and interpreting observations.

### Catalogue and lesson definitions

At the inspected revision, `features/tutorials/catalogue.py` assembles two catalogues from five definition modules. The inventory counts `Tutorial` and `TutorialStep` declarations in those modules:

| Catalogue | Module | Source | Lessons | Steps |
| --- | --- | --- | ---: | ---: |
| Spikeling | Neuron Interface | `interface.py` | 14 | 42 |
| Spikeling | Neuron Emulator | `emulator.py` | 15 | 39 |
| Spikeling | Neuron Data Analysis | `data_analysis.py` | 12 | 33 |
| Imaging | Imaging Simulation | `imaging.py` | 9 | 19 |
| Imaging | Imaging Data Analysis | `imaging_analysis.py` | 6 | 13 |
| Total | Five modules | | 56 | 146 |

Hardware lessons cover connection, presets, CC and VC, periodic and custom stimulation, noise, photoreception, synapses, STP, release, pharmacology and recording. Emulator lessons cover analogous local experiments; analysis lessons cover recording inspection, detection, alignment, averaging and condition comparisons. Imaging lessons cover source selection, indicator models, calcium/fluorescence parameters, frame rate, noise, recording and offline analysis. There is no extracellular lesson catalogue registered in this controller at this revision.

`definitions.py` contains frozen dataclasses. A `Tutorial` has an ID, title, module, description, estimated duration, hardware requirement, target page and ordered tuple of steps. A `TutorialStep` contains an ID, title, instruction, optional target widget, completion kind, hint, reveal-panel widget, confirmation text and physical-CC requirement. IDs are stable, untranslated identities; displayed titles are not identifiers. `validate_catalogue()` checks unique nonempty tutorial and globally unique step IDs, nonempty steps/page, known completion kinds and physical-CC/hardware consistency. This validation does not resolve every target or validate scientific accuracy.

### Controller and contextual guidance

```mermaid
flowchart TD
    A[Choose lesson in catalogue] --> B{Recording guard and page available?}
    B -->|Yes| C[Open module and nonmodal panel]
    B -->|No| D[Report prerequisite]
    C --> E[Resolve target and observe state]
    E --> F{Condition and confirmation satisfied?}
    F -->|No| E
    F -->|Yes| G[Enable Continue]
    G --> H[Next step or finish]
    H -->|Next| E
    H -->|Finish| I[Save completion or resume skipped step]
```

`TutorialController` creates a catalogue widget inside the main stacked page container and a frameless, nonmodal tool dialog. The Designer panel starts at 520 × 720 px with a 420 × 490 px minimum, a scrollable lesson body, draggable header and resize grip. Its initial position is clamped against the current screen; it does not continually follow the main window. The controller registers the panel with `theme_manager`. The catalogue supports search, category filtering, selection and starting a lesson; the panel offers hints, confirmation, navigation, skipping and showing relevant controls.

`WidgetTargetResolver` first looks for an object on `host.ui`, then searches descendants by object name. A target must be a visible widget at least 10 × 10 px to be outlined. `TargetHighlight` draws a contextual overlay; it is detached when the target or page changes or the lesson closes. Reveal operations may click a navigation or parameter-panel button; only navigation targets are appropriate. They must never be scientific controls. Returning to the lesson's module does not automatically change scientific values or execute its instructions.

The controller polls application state every 350 ms while a lesson is visible. It attaches a scientific sample observer only for a `spike_seen` step and removes it when leaving that step or closing the panel. Observed conditions can mark a step ready automatically, but advancing still requires the learner to select Continue (or explicitly skip). Leaving the relevant page suspends ordinary verification. Starting a lesson checks the hardware, emulator and imaging recording flags; the current guard does not inspect extracellular capture or every pending-save state.

### Evidence and verification

| Completion kind | What is observed |
| --- | --- |
| `manual` | Learner confirms the instructed action; additional attestation where specified. |
| `board_connected` | Supervisor reports a connected link. |
| `board_disconnected` | Supervisor is IDLE. |
| `cc_ready` | Board connected; GUI CC mode and physical patch control selected. |
| `spike_seen` | A new upward crossing of +20 mV in the observed Vm stream, or explicitly labelled manual observation. |
| `recording_saved` | A newly observed hardware recording start followed by inactive state, successful save, no pending save and an existing file. |
| `emulator_running` | Emulator running flag. |
| `recording_loaded` | Electrophysiology analysis recording exists. |
| `imaging_receiving` | Imaging connected flag and ready state. |
| `imaging_recording_loaded` | Imaging analysis recording exists. |

`SpikeEvidence` rejects nonfinite inputs and counts crossings only after a previous valid voltage. There is no refractory detector or causal attribution. Its +20 mV threshold is a tutorial observation, not the numerical reset criterion or a hardware TTL counter. A visible spike can be confirmed manually if the stream observer missed it. Physical CC readiness reflects the GUI's selection, not the actual knob position or an independent electrical measurement. `RecordingEvidence` polls the hardware graph; it does not verify a file's contents, checksum, completeness or scientific validity. Short record/stop cycles may occur between polls. Other recording tasks may use manual confirmation instead. Never infer a physical action or experimental conclusion solely from these checks.

### Progress and localisation

`TutorialProgress` uses the shared non-experimental user-scope INI store. Under `tutorials/v2`, `<tutorial-id>/complete` records a completion flag and `active_tutorial` / `active_step` record the current resume location. Resume keys are saved when rendering a step. Reaching the final step with any skipped steps in the current session saves the first skipped step for resume; otherwise the completion flag is written and resume keys cleared. Closing the panel stops polling, disconnects sample observation and removes the highlight. Only the resume IDs and completion flag persist, not the full set of verified/skipped steps or their evidence. Starting a different lesson or restarting may therefore lose detailed earlier progress. Completion is not evidence that every earlier step was assessed or that an experimental result is valid. Persistence errors are not explicitly checked by `TutorialProgress` after `sync()`.

Lesson prose uses `NeuronLesson` and `ImagingLesson` translation contexts, with controller messages in the relevant Qt contexts. The main-window language-change handler calls `retranslate_lesson_text()`: it refreshes the catalogue and active step rather than starting a new lesson. Preserve stable lesson/step IDs, object names, scientific units, file names and placeholders across translation. For new source messages, use `QT_TRANSLATE_NOOP` or explicitly maintain the matching context/source entries in each TS catalogue; ordinary Python strings passed to the generic runtime translator may not be discovered by `lupdate`. Recompile QM catalogues and test an open lesson when switching languages. See [Language support](#language-support).

The source checkout includes `Data/Tutorials/tutorial_CC_spikes.csv` and an explanatory README. The dataset is a synthetic regular-spiking Izhikevich example with three current pulses, without noise or synaptic input. It is not a recording from the board or current emulator, has no acquisition sidecar, and its stimulus percentages are illustrative rather than calibrated. Use it for introductory import, viewing and detection exercises; do not use it to qualify firmware, compare numerical backends or estimate real experimental uncertainty. Do not assume it is included in every packaged distribution.

### Adding and maintaining a lesson

1. Choose the correct module and a narrowly scoped teaching goal, with explicit prerequisites, an observation or comparison and a short estimated duration.
2. Add an immutable definition with new stable IDs and accurate scientific instructions; reuse existing completion kinds where possible. Do not embed serial commands, automatic scientific-control actions or implicit recording starts in the tutorial controller.
3. Resolve target and reveal-panel object names against the actual constructed interface, including dynamic widgets. Confirm that reveal actions only navigate and that manual observations are labelled as such.
4. Check hardware-disconnected, wrong-page, hidden-panel and unavailable-file paths; verify that an active experiment remains under the user's control. If adding a new completion kind, extend the validator, controller and evidence tests together.
5. Update TS/QM catalogues, review scientific language, and test dark/light appearance, text wrapping and runtime language changes. Edit Designer forms rather than generated classes if layout changes are necessary.
6. Run targeted regression tests and an interactive lesson walkthrough; record the source revision, language, backend, recording prerequisites and actual outcomes.

Existing test modules include `test_tutorials_phase1.py`, `test_tutorials_phase2a.py`, `test_tutorials_phase2a_appearance.py`, `test_spikeling_tutorial_localisation.py` and `test_imaging_tutorial_localisation.py`. They cover catalogue consistency, Designer/generated widget correspondence, evidence helpers, progress, controller restrictions, appearance and open-lesson translation. Some tests also reference historical installer workflows; review their current availability before treating them as release gates. The tests were inspected, not executed here.

| ID | Proposed acceptance criterion |
| --- | --- |
| E3-01 | Enumerate all five modules and validate unique lesson/step IDs and known completion kinds. |
| E3-02 | Resolve each target and reveal panel; ensure highlighting and navigation do not issue scientific commands. |
| E3-03 | Check recording-start guards, including extracellular capture and pending-save states when extending the guard. |
| E3-04 | Exercise board loss, wrong page and physical CC prerequisites without changing parameters automatically. |
| E3-05 | Validate spike evidence, first sample, nonfinite values, repeated threshold levels and explicitly manual observation. |
| E3-06 | Require a newly observed successful recording cycle; reject failed/pending saves and missing files. |
| E3-07 | Test Continue, Back, Skip, Close and resume, including skipped steps across sessions and settings-write failures. |
| E3-08 | Confirm observer and timer teardown on step change and panel close; ensure no duplicate sample subscriptions. |
| E3-09 | Switch languages and themes with a lesson open; preserve current page, lesson ID, step, controls and experimental state. |
| E3-10 | Verify panel positioning, resize, scrolling, status text and highlight visibility on small and scaled displays. |
| E3-11 | Validate synthetic example import and provenance; do not treat it as hardware acceptance data. |
| E3-12 | Walk through representative hardware, emulator and imaging/analysis lessons; distinguish self-reported actions from observed state. |

### Tutorial source reference

Source inspected at [`68c805ef`](https://github.com/OpenSourceNeuro/Spikeling/tree/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6):
[Tutorial package](https://github.com/OpenSourceNeuro/Spikeling/tree/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials),
[controller](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/controller.py),
[observations](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/observations.py),
[progress](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/features/tutorials/progress.py),
[Designer panel](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/spikeling_gui/ui/forms/UI_TutorialPanel.ui),
[example data provenance](https://github.com/OpenSourceNeuro/Spikeling/blob/68c805efaecda9a0f877358f12c20294c44579a9/Software/GUI%20-%20PyQt6-PySide6/Data/Tutorials/README.md).
