import os
import tempfile

# Keep the visit counter out of the project folder while testing.
os.environ.setdefault("VISITS_DB", os.path.join(tempfile.mkdtemp(), "visits.db"))
