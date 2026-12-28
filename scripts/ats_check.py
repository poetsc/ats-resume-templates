#!/usr/bin/env python3
"""
Standalone entrypoint wrapper for ats_resume_check.cli.
Works with zero pip installs: `python3 scripts/ats_check.py templates/docx/`
"""

import os
import sys

_REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_SRC_DIR = os.path.join(_REPO_ROOT, "src")
if _SRC_DIR not in sys.path:
    sys.path.insert(0, _SRC_DIR)

from ats_resume_check.cli import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
