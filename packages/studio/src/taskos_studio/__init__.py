"""Task Contract Studio — plain-English intake, contract drafting, and backend rendering."""

from taskos_studio.intake import intake
from taskos_studio.normalize import normalize
from taskos_studio.renderers import render

__all__ = ["intake", "normalize", "render"]
