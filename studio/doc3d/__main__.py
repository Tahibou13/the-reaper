# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
import os as _yo, sys as _ys; _ys.path.insert(0, _yo.path.dirname(_yo.path.dirname(_yo.path.dirname(_yo.path.abspath(__file__)))))  # licence: also when run by path
from yta_license import require as _yta_require; _yta_require()
import sys
from studio.doc3d import main
from studio.progress import live_output

live_output()                                        # 2026-11-16 (bug mwjt1kab): a title / name with an emoji prints as "?" on a cp1252 console, never a crash
main(sys.argv[1:])
