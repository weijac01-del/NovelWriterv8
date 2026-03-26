"""Allow running as: python -m workstreams.platform_reliability_governance <command>"""

import sys

from .cli import main

sys.exit(main())
