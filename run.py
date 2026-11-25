"""Start the demo on http://127.0.0.1:5000  (HR_PORT, HR_DB and HR_FAKE_TODAY can be set)."""
import os

from app import create_app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=int(os.environ.get("HR_PORT", "5000")), debug=False)
