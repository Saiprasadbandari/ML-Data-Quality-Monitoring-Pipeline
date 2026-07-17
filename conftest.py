import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parent
MODEL_SERVICE_ROOT = PROJECT_ROOT / "model_service"

for path in (PROJECT_ROOT, MODEL_SERVICE_ROOT):
    path_str = str(path)
    if path_str not in sys.path:
        sys.path.insert(0, path_str)
