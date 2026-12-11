"""Point d'entrée pour PyInstaller (équivaut à « python -m parkinsonaide »)."""
import sys

from parkinsonaide.__main__ import main

sys.exit(main())
