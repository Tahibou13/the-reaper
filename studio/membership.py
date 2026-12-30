"""Compatibility helpers: membership is granted by a valid local licence.

There is no separate Skool, GitHub, or remote membership list.
"""
from yta_license import require as _require
_require()

def state(payload=None):
    return ""

def ending(payload=None):
    return False

def lines(payload=None):
    return []

def note(what, payload=None):
    return 0, "Access is controlled by the valid licence installed on this computer."

def main(argv=None):
    print("MEMBERSHIP: access is controlled by the valid local licence.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
