
########################################################################
#                          Libraries import                            #

from __future__ import annotations
from spikeling_gui.appearance.palette import DarkSolarized

import re
from typing import Optional

from PySide6.QtCore import QEasingCurve, Property, QPropertyAnimation, QPoint, QRect, Qt
from PySide6.QtGui import QColor, QPainter
from PySide6.QtWidgets import QCheckBox


class PyToggle(QCheckBox):
    """
    Animated toggle switch (QCheckBox) rendered as a rounded track + moving circle.

    Runtime theme updates:
        - set_bg_color(...)
        - set_active_color(...)
        - set_circle_color(...)
        - apply_style(...)
    """

    def __init__(
        self,
        width: int = 40,
        height: int = 14,
        border: int = 1,
        bg_color: str = "color: rgb(108, 113, 196)",  # kept for backward compatibility
        circle_color: str = "#DDD",
        active_color: str = "00BCff",                  # kept for backward compatibility
        animation_curve: QEasingCurve.Type = QEasingCurve.OutBounce,
        animation_duration_ms: int = 500,
        parent=None,
    ):
        super().__init__(parent)

        # Geometry / interaction
        self.setFixedSize(width, height)
        self.setCursor(Qt.PointingHandCursor)
        self.border = int(border)

        # Colors (normalized to something QColor can parse reliably)
        self._bg_color = self._normalize_color(bg_color)
        self._circle_color = self._normalize_color(circle_color)
        self._active_color = self._normalize_color(active_color)

        # Animation
        self._circle_position = float(self.border)
        self.animation = QPropertyAnimation(self, b"circle_position", self)
        self.animation.setEasingCurve(animation_curve)
        self.animation.setDuration(int(animation_duration_ms))

        # State
        self.stateChanged.connect(self.start_transition)

    # -----------------------
    # Runtime styling API
    # -----------------------

    @staticmethod
    def _normalize_color(c: str) -> str:
        """
        Accepts "#RRGGBB", "RRGGBB", "rgb(r,g,b)", QColor names, and strings like:
            "color: rgb(...)" or "background-color: ..."
        Returns a normalized string that QColor(...) can parse.
        """
        if c is None:
            return "#000000"

        s = str(c).strip().rstrip(";").strip()

        # Handle "color: rgb(...)" / "background-color: ..." patterns
        if ":" in s and s.lower().startswith(("color:", "background:", "background-color:")):
            s = s.split(":", 1)[1].strip().rstrip(";").strip()

        # Handle bare hex without '#'
        if re.fullmatch(r"[0-9a-fA-F]{6}", s):
            s = "#" + s

        return s

    def set_bg_color(self, color: str) -> None:
        self._bg_color = self._normalize_color(color)
        self.update()

    def set_active_color(self, color: str) -> None:
        self._active_color = self._normalize_color(color)
        self.update()

    def set_circle_color(self, color: str) -> None:
        self._circle_color = self._normalize_color(color)
        self.update()

    def apply_style(
        self,
        *,
        bg_color: Optional[str] = None,
        active_color: Optional[str] = None,
        circle_color: Optional[str] = None,
    ) -> None:
        if bg_color is not None:
            self._bg_color = self._normalize_color(bg_color)
        if active_color is not None:
            self._active_color = self._normalize_color(active_color)
        if circle_color is not None:
            self._circle_color = self._normalize_color(circle_color)
        self.update()

    # -----------------------
    # Animated property
    # -----------------------

    @Property(float)
    def circle_position(self) -> float:
        return float(self._circle_position)

    @circle_position.setter
    def circle_position(self, pos: float) -> None:
        self._circle_position = float(pos)
        self.update()

    def start_transition(self, value: int) -> None:
        self.animation.stop()

        if value:  # checked
            self.animation.setEndValue(self.width() - self.height())
        else:      # unchecked
            self.animation.setEndValue(self.border)

        self.animation.start()

    # -----------------------
    # Interaction / painting
    # -----------------------

    def hitButton(self, pos: QPoint) -> bool:
        # Full widget clickable area
        return self.contentsRect().contains(pos)

    def paintEvent(self, e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(Qt.NoPen)

        rect = QRect(0, 0, self.width(), self.height())
        radius = self.height() / 2

        # Track color depends on checked state
        track_color = self._active_color if self.isChecked() else self._bg_color

        # Draw track
        p.setBrush(QColor(track_color))
        p.drawRoundedRect(0, 0, rect.width(), rect.height(), radius, radius)

        # Draw circle
        p.setBrush(QColor(self._circle_color))
        d = self.height() - 2 * self.border
        p.drawEllipse(int(self._circle_position), self.border, d, d)

        p.end()



########################################################################
#                         Generate Toggle Buttons                      #
########################################################################

def Buttons(self):

    # Generate toggle buttons for Spikeling Page

    # Stimulus Parameters
    self.ui.StimFre_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                            )
    self.ui.Spikeling_StimFre_toggle_layout.addWidget(self.ui.StimFre_toggleButton)
    self.ui.Spikeling_StimFre_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.StimStr_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                            )
    self.ui.Spikeling_StimStr_toggle_layout.addWidget(self.ui.StimStr_toggleButton)
    self.ui.Spikeling_StimStr_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.StimCus_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                            )
    self.ui.Spikeling_CustomStimulus_toggle_layout.addWidget(self.ui.StimCus_toggleButton)
    self.ui.Spikeling_CustomStimulus_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)


    # Neuron Parameters
    self.ui.PatchClampMode_toggleButton = PyToggle(width = 75,
                                                   bg_color='#%02x%02x%02x' % tuple(DarkSolarized[4]),
                                                   circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                   active_color='#%02x%02x%02x' % tuple(DarkSolarized[3])
                                                   )
    self.ui.Spikeling_PatchClampMode_toggle_layout.addWidget(self.ui.PatchClampMode_toggleButton)
    self.ui.Spikeling_PatchClampMode_toggle_layout.setAlignment(Qt.AlignHCenter | Qt.AlignVCenter)

    self.ui.PatchClamp_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                               )
    self.ui.Spikeling_PatchClamp_toggle_layout.addWidget(self.ui.PatchClamp_toggleButton)
    self.ui.Spikeling_PatchClamp_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Noise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                          circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                          active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                          )
    self.ui.Spikeling_Noise_toggle_layout.addWidget(self.ui.Noise_toggleButton)
    self.ui.Spikeling_Noise_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.PhotoGain_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                              circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                              active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                              )
    self.ui.Spikeling_PRGain_toggle_layout.addWidget(self.ui.PhotoGain_toggleButton)
    self.ui.Spikeling_PRGain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.PhotoDecay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                               )
    self.ui.Spikeling_PRDecay_Toggle_layout.addWidget(self.ui.PhotoDecay_toggleButton)
    self.ui.Spikeling_PRDecay_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.PhotoRecovery_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                  )
    self.ui.Spikeling_PRRecovery_toggle_layout.addWidget(self.ui.PhotoRecovery_toggleButton)
    self.ui.Spikeling_PRRecovery_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)


    # Pharmacology Parameters
    self.ui.TTX_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                                  )
    self.ui.Spikeling_Pharmacology_TTX_toggle_layout.addWidget(self.ui.TTX_toggleButton)
    self.ui.Spikeling_Pharmacology_TTX_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.TEA_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_TEA_toggle_layout.addWidget(self.ui.TEA_toggleButton)
    self.ui.Spikeling_Pharmacology_TEA_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.FourAP_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_4AP_toggle_layout.addWidget(self.ui.FourAP_toggleButton)
    self.ui.Spikeling_Pharmacology_4AP_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Apamin_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_Apamin_toggle_layout.addWidget(self.ui.Apamin_toggleButton)
    self.ui.Spikeling_Pharmacology_Apamin_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.NBQX_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_NBQX_toggle_layout.addWidget(self.ui.NBQX_toggleButton)
    self.ui.Spikeling_Pharmacology_NBQX_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.APV_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_APV_toggle_layout.addWidget(self.ui.APV_toggleButton)
    self.ui.Spikeling_Pharmacology_APV_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Gabazine_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_Gabazine_toggle_layout.addWidget(self.ui.Gabazine_toggleButton)
    self.ui.Spikeling_Pharmacology_Gabazine_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.GVIA_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                        )
    self.ui.Spikeling_Pharmacology_GVIA_toggle_layout.addWidget(self.ui.GVIA_toggleButton)
    self.ui.Spikeling_Pharmacology_GVIA_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)


    # Synapse1 Parameters
    self.ui.Synapse1_Gain_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                             circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                             active_color='#%02x%02x%02x' % tuple(DarkSolarized[7])
                                             )
    self.ui.Spikeling_Synapse1_Gain_toggle_layout.addWidget(self.ui.Synapse1_Gain_toggleButton)
    self.ui.Spikeling_Synapse1_Gain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Synapse1Decay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[7])
                                                  )
    self.ui.Spikeling_Synapse1_Decay_toggle_layout.addWidget(self.ui.Synapse1Decay_toggleButton)
    self.ui.Spikeling_Synapse1_Decay_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Synapse1Release_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[7])
                                                  )
    self.ui.Spikeling_Synapse1_Release_toggle_layout.addWidget(self.ui.Synapse1Release_toggleButton)
    self.ui.Spikeling_Synapse1_Release_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)


    self.ui.Synapse2_Gain_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                             circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                             active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                             )
    self.ui.Spikeling_Synapse2_Gain_toggle_layout.addWidget(self.ui.Synapse2_Gain_toggleButton)
    self.ui.Spikeling_Synapse2_Gain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Synapse2Decay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                  )
    self.ui.Spikeling_Synapse2_Decay_toggle_layout.addWidget(self.ui.Synapse2Decay_toggleButton)
    self.ui.Spikeling_Synapse2_Decay_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Synapse2Release_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                    circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                    active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                    )
    self.ui.Spikeling_Synapse2_Release_toggle_layout.addWidget(self.ui.Synapse2Release_toggleButton)
    self.ui.Spikeling_Synapse2_Release_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)












    # Generate toggle buttons for Emulator Page
    emulator_switches = (
        ("Emulator_PatchClampMode", 75, 3),
        ("Emulator_Synapse1_Release", 40, 7),
        ("Emulator_Synapse2_Release", 40, 10),
        *((f"Emulator_Pharmacology_{drug}", 40, 8)
          for drug in ("TTX", "TEA", "4AP", "Apamin", "NBQX", "APV", "Gabazine", "GVIA")),
    )
    for prefix, width, colour in emulator_switches:
        switch = PyToggle(
            width=width,
            bg_color="#%02x%02x%02x" % tuple(DarkSolarized[11]),
            circle_color="#%02x%02x%02x" % tuple(DarkSolarized[15]),
            active_color="#%02x%02x%02x" % tuple(DarkSolarized[colour]),
        )
        setattr(self.ui, f"{prefix}_toggleButton", switch)
        layout = getattr(self.ui, f"{prefix}_toggle_layout")
        layout.addWidget(switch)
        alignment = Qt.AlignHCenter if width == 75 else Qt.AlignLeft
        layout.setAlignment(alignment | Qt.AlignVCenter)

    self.ui.EmulatorPatchClamp_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                       circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                       active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                       )
    self.ui.EmulatorNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                          )
    self.ui.EmulatorPhotoGain_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                      circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                      active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                              )
    self.ui.EmulatorPhotoDecay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                       circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                       active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                               )
    self.ui.EmulatorPhotoRecovery_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                          circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                          active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                  )
    self.ui.EmulatorStimChoiceCurrent_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                              circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                              active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                                          )
    self.ui.EmulatorStimChoiceLight_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                              circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                              active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                                )
    self.ui.EmulatorStimFre_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                    circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                    active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                            )
    self.ui.EmulatorStimStr_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                    circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                    active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                            )
    self.ui.EmulatorStimCus_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                    circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                    active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                            )


    self.ui.EmulatorSynapse1_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                     circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                     active_color='#%02x%02x%02x' % tuple(DarkSolarized[7])
                                             )
    self.ui.EmulatorSynapse1Decay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                          circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                          active_color='#%02x%02x%02x' % tuple(DarkSolarized[7])
                                                  )
    self.ui.EmulatorSyn1_Synapse_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                         circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                         active_color='#%02x%02x%02x' % tuple(DarkSolarized[6])
                                                          )
    self.ui.EmulatorSyn1_PatchClamp_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                         )
    self.ui.EmulatorSyn1_Noise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                       circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                       active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                         )
    self.ui.EmulatorSyn1_StimDC_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                                         )
    self.ui.EmulatorSyn1_StimLight_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                           circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                           active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                        )
    self.ui.EmulatorSyn1_PhotoGain_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                           circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                           active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                           )
    self.ui.EmulatorSyn1_PhotoDecay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                           circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                           active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                           )
    self.ui.EmulatorSyn1_PhotoRecovery_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                           )


    self.ui.EmulatorSyn2_Synapse_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                         circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                         active_color='#%02x%02x%02x' % tuple(DarkSolarized[8])
                                                         )
    self.ui.EmulatorSyn2_PatchClamp_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                            )
    self.ui.EmulatorSyn2_Noise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                       circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                       active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                       )
    self.ui.EmulatorSyn2_StimDC_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[5])
                                                        )
    self.ui.EmulatorSyn2_StimLight_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                           circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                           active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                           )
    self.ui.EmulatorSynapse2_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                     circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                     active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                     )
    self.ui.EmulatorSynapse2Decay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                          circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                          active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                          )
    self.ui.EmulatorSyn2_PhotoGain_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                           circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                           active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                           )
    self.ui.EmulatorSyn2_PhotoDecay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                            )
    self.ui.EmulatorSyn2_PhotoRecovery_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                               )

    self.ui.Emulator_PatchClamp_toggle_layout.addWidget(self.ui.EmulatorPatchClamp_toggleButton)
    self.ui.Emulator_PatchClamp_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_Noise_toggle_layout.addWidget(self.ui.EmulatorNoise_toggleButton)
    self.ui.Emulator_Noise_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_Synapse1_Gain_toggle_layout.addWidget(self.ui.EmulatorSynapse1_toggleButton)
    self.ui.Emulator_Synapse1_Gain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_Synapse1_Decay_toggle_layout.addWidget(self.ui.EmulatorSynapse1Decay_toggleButton)
    self.ui.Emulator_Synapse1_Decay_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_Synapse2_Gain_toggle_layout.addWidget(self.ui.EmulatorSynapse2_toggleButton)
    self.ui.Emulator_Synapse2_Gain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_Synapse2_Decay_toggle_layout.addWidget(self.ui.EmulatorSynapse2Decay_toggleButton)
    self.ui.Emulator_Synapse2_Decay_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Emulator_StimChoice_Current_layout.addWidget(self.ui.EmulatorStimChoiceCurrent_toggleButton)
    self.ui.Emulator_StimChoice_Current_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_StimChoice_Light_layout.addWidget(self.ui.EmulatorStimChoiceLight_toggleButton)
    self.ui.Emulator_StimChoice_Light_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Emulator_StimFre_toggle_layout.addWidget(self.ui.EmulatorStimFre_toggleButton)
    self.ui.Emulator_StimFre_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_StimStr_toggle_layout.addWidget(self.ui.EmulatorStimStr_toggleButton)
    self.ui.Emulator_StimStr_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_CustomStimulus_toggle_layout.addWidget(self.ui.EmulatorStimCus_toggleButton)
    self.ui.Emulator_CustomStimulus_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_PRGain_toggle_layout.addWidget(self.ui.EmulatorPhotoGain_toggleButton)
    self.ui.Emulator_PRGain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_PRDecay_Toggle_layout.addWidget(self.ui.EmulatorPhotoDecay_toggleButton)
    self.ui.Emulator_PRDecay_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_PRRecovery_toggle_layout.addWidget(self.ui.EmulatorPhotoRecovery_toggleButton)
    self.ui.Emulator_PRRecovery_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Emulator_AuxiliaryNeuron1_Mode_Toggle_layout.addWidget(self.ui.EmulatorSyn1_Synapse_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_Mode_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_AuxiliaryNeuron1_PatchClamp_Toggle_layout.addWidget(self.ui.EmulatorSyn1_PatchClamp_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_PatchClamp_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_PatchClamp_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron1_Noise_Toggle_layout.addWidget(self.ui.EmulatorSyn1_Noise_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_Noise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_Noise_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron1_Stimulus_DC_Toggle_layout.addWidget(self.ui.EmulatorSyn1_StimDC_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_Stimulus_DC_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_StimDC_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron1_Stimulus_Light_Toggle_layout.addWidget(self.ui.EmulatorSyn1_StimLight_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_Stimulus_Light_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_StimLight_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron1_PhotoGain_toggle_layout.addWidget(self.ui.EmulatorSyn1_PhotoGain_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_PhotoGain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_PhotoGain_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron1_PhotoDecay_toggle_layout.addWidget(self.ui.EmulatorSyn1_PhotoDecay_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_PhotoDecay_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_PhotoDecay_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron1_PhotoRecovery_toggle_layout.addWidget(self.ui.EmulatorSyn1_PhotoRecovery_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron1_PhotoRecovery_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn1_PhotoRecovery_toggleButton.setEnabled(False)

    self.ui.Emulator_AuxiliaryNeuron2_Mode_Toggle_layout.addWidget(self.ui.EmulatorSyn2_Synapse_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_Mode_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Emulator_AuxiliaryNeuron2_PatchClamp_Toggle_layout.addWidget(self.ui.EmulatorSyn2_PatchClamp_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_PatchClamp_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_PatchClamp_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron2_Noise_Toggle_layout.addWidget(self.ui.EmulatorSyn2_Noise_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_Noise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_Noise_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron2_Stimulus_DC_Toggle_layout.addWidget(self.ui.EmulatorSyn2_StimDC_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_Stimulus_DC_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_StimDC_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron2_Stimulus_Light_Toggle_layout.addWidget(self.ui.EmulatorSyn2_StimLight_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_Stimulus_Light_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_StimLight_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron2_PhotoGain_toggle_layout.addWidget(self.ui.EmulatorSyn2_PhotoGain_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_PhotoGain_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_PhotoGain_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron2_PhotoDecay_toggle_layout.addWidget(self.ui.EmulatorSyn2_PhotoDecay_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_PhotoDecay_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_PhotoDecay_toggleButton.setEnabled(False)
    self.ui.Emulator_AuxiliaryNeuron2_PhotoRecovery_toggle_layout.addWidget(self.ui.EmulatorSyn2_PhotoRecovery_toggleButton)
    self.ui.Emulator_AuxiliaryNeuron2_PhotoRecovery_toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.EmulatorSyn2_PhotoRecovery_toggleButton.setEnabled(False)



    # Generate toggle buttons for Imaging Page
    self.ui.Imaging_Df_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                               )
    self.ui.Imaging_Linear_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                   circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                   active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                   )
    self.ui.Imaging_Equilibrium_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                        )
    self.ui.Imaging_Logistic_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                     circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                     active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                     )
    self.ui.Imaging_FrameRate_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                      circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                      active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                      )
    self.ui.Imaging_PMT_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                )
    self.ui.Imaging_Laser_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                  circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                  active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                  )

    self.ui.Imaging_CalciumRise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                         )
    self.ui.Imaging_CalciumDecay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                         circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                         active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                         )
    self.ui.Imaging_CalciumJump_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                        circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                        active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                        )
    self.ui.Imaging_CalciumNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                         circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                         active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                         )
    self.ui.Imaging_CalciumBaseline_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                            circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                            active_color='#%02x%02x%02x' % tuple(DarkSolarized[10])
                                                            )

    self.ui.Imaging_IndRise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                    circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                    active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                    )
    self.ui.Imaging_IndDecay_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                    circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                    active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                    )
    self.ui.Imaging_DFF_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                )
    self.ui.Imaging_kd_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                               )
    self.ui.Imaging_Hill_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                 circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                 active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                 )
    self.ui.Imaging_PhotoShotNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                           circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                           active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                           )
    self.ui.Imaging_FluoNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                      circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                      active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                      )
    self.ui.Imaging_FluoScale_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                      circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                      active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                      )
    self.ui.Imaging_FluoOffset_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                       circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                       active_color='#%02x%02x%02x' % tuple(DarkSolarized[4])
                                                       )

    self.ui.Imaging_Df_Toggle_layout.addWidget(self.ui.Imaging_Df_toggleButton)
    self.ui.Imaging_Df_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_Linear_Toggle_layout.addWidget(self.ui.Imaging_Linear_toggleButton)
    self.ui.Imaging_Linear_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_Equilibrium_Toggle_layout.addWidget(self.ui.Imaging_Equilibrium_toggleButton)
    self.ui.Imaging_Equilibrium_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_Equilibrium_toggleButton.setChecked(True)
    self.ui.Imaging_Logistic_Toggle_layout.addWidget(self.ui.Imaging_Logistic_toggleButton)
    self.ui.Imaging_Logistic_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_FrameRate_Toggle_layout.addWidget(self.ui.Imaging_FrameRate_toggleButton)
    self.ui.Imaging_FrameRate_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_PMT_Toggle_layout.addWidget(self.ui.Imaging_PMT_toggleButton)
    self.ui.Imaging_PMT_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_Laser_Toggle_layout.addWidget(self.ui.Imaging_Laser_toggleButton)
    self.ui.Imaging_Laser_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Imaging_CalciumRise_Toggle_layout.addWidget(self.ui.Imaging_CalciumRise_toggleButton)
    self.ui.Imaging_CalciumRise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_CalciumDecay_Toggle_layout.addWidget(self.ui.Imaging_CalciumDecay_toggleButton)
    self.ui.Imaging_CalciumDecay_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_CalciumJump_Toggle_layout.addWidget(self.ui.Imaging_CalciumJump_toggleButton)
    self.ui.Imaging_CalciumJump_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_CalciumNoise_Toggle_layout.addWidget(self.ui.Imaging_CalciumNoise_toggleButton)
    self.ui.Imaging_CalciumNoise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_CalciumBaseline_Toggle_layout.addWidget(self.ui.Imaging_CalciumBaseline_toggleButton)
    self.ui.Imaging_CalciumBaseline_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    self.ui.Imaging_kd_Toggle_layout.addWidget(self.ui.Imaging_kd_toggleButton)
    self.ui.Imaging_kd_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_Hill_Toggle_layout.addWidget(self.ui.Imaging_Hill_toggleButton)
    self.ui.Imaging_Hill_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_IndRise_Toggle_layout.addWidget(self.ui.Imaging_IndRise_toggleButton)
    self.ui.Imaging_IndRise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_IndDecay_Toggle_layout.addWidget(self.ui.Imaging_IndDecay_toggleButton)
    self.ui.Imaging_IndDecay_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_DFF_Toggle_layout.addWidget(self.ui.Imaging_DFF_toggleButton)
    self.ui.Imaging_DFF_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_PhotoShotNoise_Toggle_layout.addWidget(self.ui.Imaging_PhotoShotNoise_toggleButton)
    self.ui.Imaging_PhotoShotNoise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_FluoNoise_Toggle_layout.addWidget(self.ui.Imaging_FluoNoise_toggleButton)
    self.ui.Imaging_FluoNoise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_FluoScale_Toggle_layout.addWidget(self.ui.Imaging_FluoScale_toggleButton)
    self.ui.Imaging_FluoScale_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.Imaging_FluoOffset_Toggle_layout.addWidget(self.ui.Imaging_FluoOffset_toggleButton)
    self.ui.Imaging_FluoOffset_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)





# Generate toggle buttons for Imaging Page
    self.ui.ExtraCellular_SignalMode_toggleButton = PyToggle(width = 60,
                                                bg_color='#%02x%02x%02x' % tuple(DarkSolarized[5]),
                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[7]))
    self.ui.ExtraCellular_Spread_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                               circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                               active_color='#%02x%02x%02x' % tuple(DarkSolarized[5]))
    self.ui.ExtraCellular_BaselineNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                   circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                   active_color='#%02x%02x%02x' % tuple(DarkSolarized[4]))
    self.ui.ExtraCellular_SharedNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                   circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                   active_color='#%02x%02x%02x' % tuple(DarkSolarized[4]))
    self.ui.ExtraCellular_HumNoise_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                   circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                   active_color='#%02x%02x%02x' % tuple(DarkSolarized[4]))
    self.ui.ExtraCellular_CAR_toggleButton = PyToggle(bg_color='#%02x%02x%02x' % tuple(DarkSolarized[11]),
                                                   circle_color='#%02x%02x%02x' % tuple(DarkSolarized[15]),
                                                   active_color='#%02x%02x%02x' % tuple(DarkSolarized[4]))


    self.ui.ExtraCellular_SignalMode_Toggle_layout.addWidget(self.ui.ExtraCellular_SignalMode_toggleButton)
    self.ui.ExtraCellular_SignalMode_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.ExtraCellular_Spread_Toggle_layout.addWidget(self.ui.ExtraCellular_Spread_toggleButton)
    self.ui.ExtraCellular_Spread_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.ExtraCellular_BaselineNoise_Toggle_layout.addWidget(self.ui.ExtraCellular_BaselineNoise_toggleButton)
    self.ui.ExtraCellular_BaselineNoise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.ExtraCellular_SharedNoise_Toggle_layout.addWidget(self.ui.ExtraCellular_SharedNoise_toggleButton)
    self.ui.ExtraCellular_SharedNoise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.ExtraCellular_HumNoise_Toggle_layout.addWidget(self.ui.ExtraCellular_HumNoise_toggleButton)
    self.ui.ExtraCellular_HumNoise_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    self.ui.ExtraCellular_CAR_Toggle_layout.addWidget(self.ui.ExtraCellular_CAR_toggleButton)
    self.ui.ExtraCellular_CAR_Toggle_layout.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)

    # These switches use adjacent labels instead of text on the widget.
    for toggle, name, tip in (
        (self.ui.StimFre_toggleButton, self.tr("Stimulus frequency"),
         self.tr("Set the built-in stimulus frequency from the GUI. Switch off to return control to the board knob.")),
        (self.ui.StimStr_toggleButton, self.tr("Stimulus amplitude"),
         self.tr("Set the built-in stimulus amplitude from the GUI. Switch off to return control to the board knob.")),
        (self.ui.StimCus_toggleButton, self.tr("Custom stimulus playback"),
         self.tr("Start or stop the loaded waveform. Playback takes over the built-in frequency and amplitude controls.")),
        (self.ui.PatchClampMode_toggleButton, self.tr("Clamp mode"),
         self.tr("Switch between applying current and setting a target voltage. Changing mode ends an active recording.")),
        (self.ui.PatchClamp_toggleButton, self.tr("Clamp command override"),
         self.tr("Set the clamp command from the GUI. Switch off to return control to the board knob.")),
        (self.ui.Noise_toggleButton, self.tr("Noise override"),
         self.tr("Set random input current from the GUI. Switch off to return control to the board knob.")),
        (self.ui.PhotoGain_toggleButton, self.tr("Light response gain override"),
         self.tr("Set light response gain from the GUI. Switch off to return control to the board knob.")),
        (self.ui.PhotoDecay_toggleButton, self.tr("Light response decay"),
         self.tr("Override the preset for how quickly the light response fades.")),
        (self.ui.PhotoRecovery_toggleButton, self.tr("Light response recovery"),
         self.tr("Override the preset for how quickly sensitivity to light returns.")),
        (self.ui.Synapse1_Gain_toggleButton, self.tr("Synapse 1 gain override"),
         self.tr("Set Synapse 1 gain from the GUI. Switch off to return control to the board knob.")),
        (self.ui.Synapse1Decay_toggleButton, self.tr("Synapse 1 decay"),
         self.tr("Override the preset for how quickly the current from Synapse 1 fades.")),
        (self.ui.Synapse1Release_toggleButton, self.tr("Synapse 1 probabilistic release"),
         self.tr("Give each release site a chance to release transmitter when an incoming spike arrives.")),
        (self.ui.Synapse2_Gain_toggleButton, self.tr("Synapse 2 gain override"),
         self.tr("Set Synapse 2 gain from the GUI. Switch off to return control to the board knob.")),
        (self.ui.Synapse2Decay_toggleButton, self.tr("Synapse 2 decay"),
         self.tr("Override the preset for how quickly the current from Synapse 2 fades.")),
        (self.ui.Synapse2Release_toggleButton, self.tr("Synapse 2 probabilistic release"),
         self.tr("Give each release site a chance to release transmitter when an incoming spike arrives.")),
        (self.ui.TTX_toggleButton, self.tr("TTX enabled"),
         self.tr("Apply TTX at the selected concentration. Switch off to remove its effect.")),
        (self.ui.TEA_toggleButton, self.tr("TEA enabled"),
         self.tr("Apply TEA at the selected concentration. Switch off to remove its effect.")),
        (self.ui.FourAP_toggleButton, self.tr("4-AP enabled"),
         self.tr("Apply 4-AP at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Apamin_toggleButton, self.tr("Apamin enabled"),
         self.tr("Apply Apamin at the selected concentration. Switch off to remove its effect.")),
        (self.ui.NBQX_toggleButton, self.tr("NBQX enabled"),
         self.tr("Apply NBQX at the selected concentration. Switch off to remove its effect.")),
        (self.ui.APV_toggleButton, self.tr("APV enabled"),
         self.tr("Apply APV at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Gabazine_toggleButton, self.tr("Gabazine enabled"),
         self.tr("Apply Gabazine at the selected concentration. Switch off to remove its effect.")),
        (self.ui.GVIA_toggleButton, self.tr("ω-GVIA enabled"),
         self.tr("Apply ω-GVIA at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_PatchClampMode_toggleButton, self.tr("Clamp mode"),
         self.tr("Switch between applying current and setting a target voltage. Changing mode ends an active recording.")),
        (self.ui.EmulatorPatchClamp_toggleButton, self.tr("Clamp command"),
         self.tr("Set the clamp command manually. Switch off to restore the default command for this mode.")),
        (self.ui.EmulatorNoise_toggleButton, self.tr("Noise"),
         self.tr("Add adjustable random input current. Switch off to remove it.")),
        (self.ui.EmulatorPhotoGain_toggleButton, self.tr("Light response gain"),
         self.tr("Adjust the neuron's sensitivity to simulated light. Switch off to restore the preset.")),
        (self.ui.EmulatorPhotoDecay_toggleButton, self.tr("Light response decay"),
         self.tr("Adjust how quickly the light response fades. Switch off to restore the preset.")),
        (self.ui.EmulatorPhotoRecovery_toggleButton, self.tr("Light response recovery"),
         self.tr("Adjust how quickly sensitivity to light returns. Switch off to restore the preset.")),
        (self.ui.EmulatorStimChoiceCurrent_toggleButton, self.tr("Current stimulus"),
         self.tr("Apply the stimulus directly as current to the main neuron.")),
        (self.ui.EmulatorStimChoiceLight_toggleButton, self.tr("Light stimulus"),
         self.tr("Apply the stimulus through the main neuron's simulated light sensor.")),
        (self.ui.EmulatorStimFre_toggleButton, self.tr("Stimulus frequency"),
         self.tr("Adjust built-in stimulus frequency. Switch off to restore the default.")),
        (self.ui.EmulatorStimStr_toggleButton, self.tr("Stimulus amplitude"),
         self.tr("Adjust built-in stimulus amplitude. Switch off to restore the default.")),
        (self.ui.EmulatorStimCus_toggleButton, self.tr("Custom stimulus playback"),
         self.tr("Start or stop the loaded waveform. Playback takes over the built-in frequency and amplitude controls.")),
        (self.ui.EmulatorSynapse1_toggleButton, self.tr("Synapse 1 gain"),
         self.tr("Adjust the sign and strength of Synapse 1 current. Switch off to restore the preset.")),
        (self.ui.EmulatorSynapse1Decay_toggleButton, self.tr("Synapse 1 decay"),
         self.tr("Adjust how quickly the current from Synapse 1 fades. Switch off to restore the preset.")),
        (self.ui.Emulator_Synapse1_Release_toggleButton, self.tr("Synapse 1 probabilistic release"),
         self.tr("Give each release site a chance to release transmitter when an incoming spike arrives.")),
        (self.ui.EmulatorSyn1_Synapse_toggleButton, self.tr("Connect auxiliary neuron 1"),
         self.tr("Route spikes and membrane voltage from this auxiliary neuron to Synapse 1.")),
        (self.ui.EmulatorSyn1_PatchClamp_toggleButton, self.tr("Auxiliary neuron 1 injected current"),
         self.tr("Set the current injected directly into this auxiliary neuron. Switch off to restore the default.")),
        (self.ui.EmulatorSyn1_Noise_toggleButton, self.tr("Auxiliary neuron 1 noise"),
         self.tr("Add adjustable random input current to this auxiliary neuron. Switch off to remove it.")),
        (self.ui.EmulatorSyn1_StimDC_toggleButton, self.tr("Auxiliary neuron 1 current stimulus"),
         self.tr("Send the main stimulus directly to this auxiliary neuron as current.")),
        (self.ui.EmulatorSyn1_StimLight_toggleButton, self.tr("Auxiliary neuron 1 light stimulus"),
         self.tr("Send the main stimulus through this auxiliary neuron's simulated light sensor.")),
        (self.ui.EmulatorSyn1_PhotoGain_toggleButton, self.tr("Auxiliary neuron 1 light response gain"),
         self.tr("Adjust light sensitivity. Select the auxiliary neuron's light stimulus to enable this control.")),
        (self.ui.EmulatorSyn1_PhotoDecay_toggleButton, self.tr("Auxiliary neuron 1 light response decay"),
         self.tr("Adjust how quickly this auxiliary neuron's light response fades.")),
        (self.ui.EmulatorSyn1_PhotoRecovery_toggleButton, self.tr("Auxiliary neuron 1 light response recovery"),
         self.tr("Adjust how quickly this auxiliary neuron's light sensitivity returns.")),
        (self.ui.EmulatorSynapse2_toggleButton, self.tr("Synapse 2 gain"),
         self.tr("Adjust the sign and strength of Synapse 2 current. Switch off to restore the preset.")),
        (self.ui.EmulatorSynapse2Decay_toggleButton, self.tr("Synapse 2 decay"),
         self.tr("Adjust how quickly the current from Synapse 2 fades. Switch off to restore the preset.")),
        (self.ui.Emulator_Synapse2_Release_toggleButton, self.tr("Synapse 2 probabilistic release"),
         self.tr("Give each release site a chance to release transmitter when an incoming spike arrives.")),
        (self.ui.EmulatorSyn2_Synapse_toggleButton, self.tr("Connect auxiliary neuron 2"),
         self.tr("Route spikes and membrane voltage from this auxiliary neuron to Synapse 2.")),
        (self.ui.EmulatorSyn2_PatchClamp_toggleButton, self.tr("Auxiliary neuron 2 injected current"),
         self.tr("Set the current injected directly into this auxiliary neuron. Switch off to restore the default.")),
        (self.ui.EmulatorSyn2_Noise_toggleButton, self.tr("Auxiliary neuron 2 noise"),
         self.tr("Add adjustable random input current to this auxiliary neuron. Switch off to remove it.")),
        (self.ui.EmulatorSyn2_StimDC_toggleButton, self.tr("Auxiliary neuron 2 current stimulus"),
         self.tr("Send the main stimulus directly to this auxiliary neuron as current.")),
        (self.ui.EmulatorSyn2_StimLight_toggleButton, self.tr("Auxiliary neuron 2 light stimulus"),
         self.tr("Send the main stimulus through this auxiliary neuron's simulated light sensor.")),
        (self.ui.EmulatorSyn2_PhotoGain_toggleButton, self.tr("Auxiliary neuron 2 light response gain"),
         self.tr("Adjust light sensitivity. Select the auxiliary neuron's light stimulus to enable this control.")),
        (self.ui.EmulatorSyn2_PhotoDecay_toggleButton, self.tr("Auxiliary neuron 2 light response decay"),
         self.tr("Adjust how quickly this auxiliary neuron's light response fades.")),
        (self.ui.EmulatorSyn2_PhotoRecovery_toggleButton, self.tr("Auxiliary neuron 2 light response recovery"),
         self.tr("Adjust how quickly this auxiliary neuron's light sensitivity returns.")),
        (self.ui.Emulator_Pharmacology_TTX_toggleButton, self.tr("TTX enabled"),
         self.tr("Apply TTX at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_TEA_toggleButton, self.tr("TEA enabled"),
         self.tr("Apply TEA at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_4AP_toggleButton, self.tr("4-AP enabled"),
         self.tr("Apply 4-AP at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_Apamin_toggleButton, self.tr("Apamin enabled"),
         self.tr("Apply Apamin at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_NBQX_toggleButton, self.tr("NBQX enabled"),
         self.tr("Apply NBQX at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_APV_toggleButton, self.tr("APV enabled"),
         self.tr("Apply APV at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_Gabazine_toggleButton, self.tr("Gabazine enabled"),
         self.tr("Apply Gabazine at the selected concentration. Switch off to remove its effect.")),
        (self.ui.Emulator_Pharmacology_GVIA_toggleButton, self.tr("ω-GVIA enabled"),
         self.tr("Apply ω-GVIA at the selected concentration. Switch off to remove its effect.")),
    ):
        toggle.setAccessibleName(name)
        toggle.setToolTip(tip)
