"""Exec a command with a 5 GiB virtual-address limit; reserve 1 GiB for checks."""
import os
import resource
import sys

limit = 5 * 1024**3
resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
os.execvp(sys.argv[1], sys.argv[1:])
