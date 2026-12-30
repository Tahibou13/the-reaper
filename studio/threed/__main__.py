# The Reaper (Auto B-Roll Studio) - (c) 2026 Papa Tahibou TALL, Griovo. Proprietary software; see LICENSE.
import sys
from studio.progress import live_output
from studio.threed import build, render, check, preview, __doc__

live_output()                                        # 2026-11-16 (bug mwjt1kab): a title / name with an emoji prints as "?" on a cp1252 console, never a crash
if len(sys.argv) < 3:
    sys.exit(__doc__)
{"build": build, "render": render, "check": check, "preview": preview}[sys.argv[1]](*sys.argv[2:4])
