"""The repository's root on the import path, for the site builder (``docsite``)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
