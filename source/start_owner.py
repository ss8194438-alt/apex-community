"""Only an explicit interactive launch opens the UI."""
from pathlib import Path
import sys
if __name__ == '__main__':
    sys.path.insert(0,str(Path(__file__).resolve().parent))
    from owner import main
    main()
