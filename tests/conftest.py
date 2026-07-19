from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

# Set up test environment.
# Keep local defaults, but do not override values explicitly passed by Docker/CI.
os.environ.setdefault('APP_ENV', 'testing')
os.environ.setdefault(
    'DATABASE_URL',
    'postgresql://fds_user:fds_password@127.0.0.1:5432/fds_test'
)
os.environ.setdefault(
    'SESSION_SECRET_KEY',
    'test-secret-key-for-testing-only-32-chars-minimum'
)