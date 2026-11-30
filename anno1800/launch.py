"""Start this game's console launcher or worker through the shared runtime."""
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
from shared.anno_launcher import run

if __name__ == '__main__':
    sys.exit(run(ROOT, 'anno1800'))
