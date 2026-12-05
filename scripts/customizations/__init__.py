"""Glyph customizations applied to Roboto Mono, in order.

To add one, write a Customization subclass in a new module (see base.py for
the contract the build enforces) and append an instance to CUSTOMIZATIONS.
These modules run inside FontForge's Python.
"""

from .a_tail import StraightTailA
from .at_bowl import UprightAt
from .base import Customization, CustomizationError, Style, apply_customizations
from .braces import FlatBraces
from .brackets import LongerBrackets
from .comma import StraightComma
from .currency_bars import FullCurrencyBars
from .e_terminal import FlatTerminalE
from .flat_hooks import FlatHooks
from .g_spur import SpurG
from .one_foot import FootedOne
from .open_six_nine import OpenSixNine
from .parens import FlatParens
from .percent import FullPercentSlash
from .punctuation_dots import LargerDots
from .q_tail import FlatTailQ
from .r_serifs import SlabR
from .t_top import TallerT
from .tittle import Tittles
from .y_tail import StraightTailY
from .zero_dot import DottedZero

CUSTOMIZATIONS = (
    StraightComma(),
    Tittles(),
    StraightTailY(),
    TallerT(),
    LongerBrackets(),
    FlatParens(),
    FlatBraces(),
    StraightTailA(),
    UprightAt(),
    FullPercentSlash(),
    SlabR(),
    FullCurrencyBars(),
    SpurG(),
    FlatTailQ(),
    DottedZero(),
    # After DottedZero, whose dot is upstream's period, scaled down.
    LargerDots(),
    FootedOne(),
    OpenSixNine(),
    FlatHooks(),
    FlatTerminalE(),
)

__all__ = [
    "CUSTOMIZATIONS",
    "Customization",
    "CustomizationError",
    "Style",
    "apply_customizations",
]
