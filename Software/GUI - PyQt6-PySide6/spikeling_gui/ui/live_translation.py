"""Refresh Designer captions in place on the pages enabled for live translation."""
from functools import partial
from xml.etree import ElementTree

from PySide6.QtCore import QCoreApplication, QSignalBlocker
from PySide6.QtWidgets import QTabWidget

from spikeling_gui.features.electrophysiology_data_analysis.translation import CONTEXT as ANALYSIS_CONTEXT
from spikeling_gui.paths import resource_path
from spikeling_gui.preferences import PRODUCT_WORD, localise_product_text
from spikeling_gui.version import __version__


PILOT_PAGES = ("page_Settings", "page_Spikeling_NeuronInterface", "page_Spikeling_NeuronEmulator")
NAVIGATION = ("SpikelingMenu_pushButton", "Neuron_pushButton", "NeuronEmulator_pushButton", "SettingsMenu_pushButton")
PROPERTIES = ("text", "title", "toolTip", "statusTip", "whatsThis", "placeholderText", "accessibleName", "accessibleDescription")
SHELL_CONTEXT = "SpikelingShell"
SHELL_VERSION_LABELS = {"appTitle_pushButton", "mainbody_header_text"}
SHELL_CHROME_LABELS = SHELL_VERSION_LABELS | {"mainbody_footer_license_label"}
SHELL_OWNED_ELSEWHERE = {"NeuronTutorial_pushButton", "NeuronDataAnalysis_pushButton"}
SHELL_TAB_PREFIXES = ("About_nav", "ImagingAnalysis_nav")
STATIC_ITEM_TEXT = (
    "Emulator_NeuronModeComboBox",
    "Emulator_AuxiliaryNeuron1_Mode_comboBox",
    "Emulator_AuxiliaryNeuron2_Mode_comboBox",
    "Emulator_PatchClamp_MembraneModel_comboBox",
    "Emulator_Synapse1_STP_comboBox",
    "Emulator_Synapse2_STP_comboBox",
    "Spikeling_NeuronModeComboBox",
    "Spikeling_PatchClamp_MembraneModel_comboBox",
    "Spikeling_Synapse1_STP_comboBox",
    "Spikeling_Synapse2_STP_comboBox",
)


def widget_messages(widget, *, include_items=False):
    name = widget.get("name")
    for prop in widget.findall("property"):
        key = prop.get("name")
        if key in PROPERTIES and (key != "text" or widget.get("class") != "QLineEdit"):
            yield name, key, None, prop.find("string")
    yield name, "tab", None, widget.find("./attribute[@name='title']/string")
    yield name, "tab_tooltip", None, widget.find("./attribute[@name='toolTip']/string")
    if include_items:
        for index, column in enumerate(widget.findall("column")):
            yield name, "column", index, column.find("./property[@name='text']/string")
    if name in STATIC_ITEM_TEXT or (include_items and widget.get("class") == "QComboBox"):
        for index, item in enumerate(widget.findall("item")):
            yield name, "item", index, item.find("./property[@name='text']/string")


def designer_messages(form):
    """Include shared static captions so they also revert when switching back."""
    widgets = {widget.get("name"): widget for widget in form.iter("widget")}
    pilot = {name: widgets[name] for name in NAVIGATION}
    for page in PILOT_PAGES:
        pilot.update((widget.get("name"), widget) for widget in widgets[page].iter("widget"))
    messages = [entry for widget in pilot.values() for entry in widget_messages(widget)
                if entry[3] is not None and entry[3].text and entry[3].get("notr") != "true"]
    yield from messages

    shared = {string.text for _, _, _, string in messages if string.get("comment") is None}
    for name, widget in widgets.items():
        if name not in pilot:
            yield from (entry for entry in widget_messages(widget)
                        if entry[3] is not None and entry[3].text in shared
                        and entry[3].get("comment") is None and entry[3].get("notr") != "true")


def shell_messages(form):
    """Collect the application frame and tab navigation from the form."""
    def walk(element, in_page=False):
        name = element.get("name", "")
        if element.tag == "widget":
            in_page = in_page or name.startswith("page_")
            if name not in SHELL_OWNED_ELSEWHERE:
                is_chrome = (not in_page or name in SHELL_CHROME_LABELS
                             or name.startswith(SHELL_TAB_PREFIXES))
                for entry in widget_messages(element):
                    _, prop, _, string = entry
                    if ((is_chrome or prop in ("tab", "tab_tooltip"))
                            and string is not None and string.text and string.get("notr") != "true"):
                        yield entry
        for child in element:
            yield from walk(child, in_page)

    yield from walk(form.getroot())


def analysis_messages(form):
    """Keep analysis terminology specific to the electrophysiology page."""
    page = form.find(".//widget[@name='page_Spikeling_DataAnalysis']")
    navigation = form.find(".//widget[@name='NeuronDataAnalysis_pushButton']")
    for widget in (navigation, *page.iter("widget")):
        for entry in widget_messages(widget, include_items=True):
            string = entry[3]
            if string is not None and string.text and string.get("notr") != "true":
                yield entry


def extracellular_scope_messages(form):
    page = form.find(".//widget[@name='page_ExtraCellular_Scope']")
    navigation = form.find(".//widget[@name='ExtraCellularScope_pushButton']")
    for widget in (navigation, *page.iter("widget")):
        yield from widget_messages(widget, include_items=True)


def imaging_analysis_messages(form):
    page = form.find(".//widget[@name='page_Imaging_DataAnalysis']")
    navigation = form.find(".//widget[@name='ImagingDataAnalysis_pushButton']")
    for widget in (navigation, *page.iter("widget")):
        yield from widget_messages(widget, include_items=True)


def imaging_simulation_messages(form):
    page = form.find(".//widget[@name='page_Imaging_ImagingSimulation']")
    navigation = form.find(".//widget[@name='ImagingStimulation_pushButton']")
    for widget in (navigation, *page.iter("widget")):
        yield from widget_messages(widget, include_items=widget.get("name") == "Imaging_Source_comboBox")


def about_messages(form):
    page = form.find(".//widget[@name='page_About']")
    for widget in page.iter("widget"):
        name = widget.get("name")
        if name.startswith(("About_modelEntry_", "About_ref_")):
            continue
        for entry in widget_messages(widget):
            yield entry
        for prop in ("description", "html"):
            yield name, prop, None, widget.find(f"./property[@name='{prop}']/string")


def product_messages(form):
    """Include captions whose product name may change outside fully translated pages."""
    for widget in form.iter("widget"):
        rich = (widget.get("name"), "html", None, widget.find("./property[@name='html']/string"))
        for entry in (*widget_messages(widget, include_items=True), rich):
            string = entry[3]
            if (string is not None and string.text and string.get("notr") != "true"
                    and PRODUCT_WORD.search(string.text)):
                yield entry


def set_item_text(widget, index, text):
    with QSignalBlocker(widget):
        widget.setItemText(index, text)


class DesignerText:
    """Update design-time captions while preserving controller-owned values."""

    def __init__(self, ui):
        form = resource_path("spikeling_gui", "ui", "forms", "UI_Spikeling.ui")
        if not form.is_file():
            raise FileNotFoundError(f"Missing Designer form for translation: {form}")
        document = ElementTree.parse(form)
        self._context = document.findtext("class")
        self._bindings = []
        analysis = list(analysis_messages(document))
        analysis_keys = {entry[:3] for entry in analysis}
        shell = [entry for entry in shell_messages(document) if entry[:3] not in analysis_keys]
        pages = [
            (entry, context)
            for name, context in (("NeuronGenerator", "NeuronGenerator"),
                                  ("StimulusGenerator", "StimulusGenerator"),
                                  ("GitHub", "GitHubPage"))
            for widget in document.find(f".//widget[@name='page_{name}']").iter("widget")
            for entry in widget_messages(widget, include_items=True)
            if entry[3] is not None and entry[3].text and entry[3].get("notr") != "true"
        ]
        pages.extend(
            (entry, "ExtracellularScope") for entry in extracellular_scope_messages(document)
            if entry[3] is not None and entry[3].text and entry[3].get("notr") != "true"
        )
        pages.extend(
            (entry, "ImagingAnalysis") for entry in imaging_analysis_messages(document)
            if entry[3] is not None and entry[3].text and entry[3].get("notr") != "true"
        )
        pages.extend(
            (entry, "ImagingSimulation") for entry in imaging_simulation_messages(document)
            if entry[3] is not None and entry[3].text and entry[3].get("notr") != "true"
        )
        about = [entry for entry in about_messages(document)
                 if entry[3] is not None and entry[3].text and entry[3].get("notr") != "true"]
        about_keys = {entry[:3] for entry in about}
        page_keys = about_keys | {entry[:3] for entry, _ in pages}
        scoped_keys = analysis_keys | page_keys | {entry[:3] for entry in shell}
        messages = {entry[:3]: entry for entry in product_messages(document)}
        messages.update((entry[:3], entry) for entry in designer_messages(document))
        for (name, prop, index, string), context in (
            *((entry, self._context) for key, entry in messages.items() if key not in scoped_keys),
            *((entry, ANALYSIS_CONTEXT) for entry in analysis),
            *((entry, SHELL_CONTEXT) for entry in shell if entry[:3] not in page_keys),
            *((entry, "AboutPage") for entry in about),
            *pages,
        ):
            widget = getattr(ui, name, None)
            if widget is None:
                continue
            if prop in ("tab", "tab_tooltip"):
                tab = widget.parentWidget()
                while tab is not None and not isinstance(tab, QTabWidget):
                    tab = tab.parentWidget()
                if tab is None:
                    continue
                tab_index = tab.indexOf(widget)
                if tab_index < 0:
                    continue
                if prop == "tab":
                    read = partial(tab.tabText, tab_index)
                    write = partial(tab.setTabText, tab_index)
                else:
                    read = partial(tab.tabToolTip, tab_index)
                    write = partial(tab.setTabToolTip, tab_index)
            elif prop == "column":
                header = widget.horizontalHeaderItem(index)
                read, write = header.text, header.setText
            elif prop == "item":
                if name == "Spikeling_NeuronModeComboBox":
                    widget.setItemData(index, string.text)
                read = partial(widget.itemText, index)
                write = partial(set_item_text, widget, index)
            else:
                read = partial(widget.property, prop)
                write = partial(widget.setProperty, prop)
            source, comment = string.text, string.get("comment")
            initial = read() if prop == "html" else QCoreApplication.translate(self._context, source, comment)
            versioned = context == SHELL_CONTEXT and name in SHELL_VERSION_LABELS and prop == "text"
            self._bindings.append((context, source, comment, read, write, initial, versioned))

    def refresh(self):
        updated = []
        for context, source, comment, read, write, previous, versioned in self._bindings:
            translated = localise_product_text(QCoreApplication.translate(context, source, comment))
            if versioned:
                translated = translated.replace("{version}", __version__)
            current = read()
            if current == previous and current != translated:
                write(translated)
                translated = read()
            updated.append((context, source, comment, read, write, translated, versioned))
        self._bindings = updated
