"""Entry point of Phonecast.exe (packed by PyInstaller)."""

import sys

from phonecast import osenv

if __name__ == "__main__":
    # No console in the packed program: what it prints goes to a log file.
    if "--help" not in sys.argv and "-h" not in sys.argv:
        osenv.redirect_output_to_log()
    from phonecast.__main__ import main
    sys.exit(main())
