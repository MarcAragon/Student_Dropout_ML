from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

TEST_STORAGE = Path(tempfile.mkdtemp(prefix="desercion-tests-"))
os.environ["DESERCION_STORAGE_DIR"] = str(TEST_STORAGE)
os.environ["DESERCION_DB_PATH"] = str(TEST_STORAGE / "app.db")
os.environ["DESERCION_ADMIN_USER"] = "admin"
os.environ["DESERCION_ADMIN_PASSWORD"] = "admin"