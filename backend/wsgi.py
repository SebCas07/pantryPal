"""WSGI entry point for PantryPal."""
# AI-assisted: WSGI startup was debugged with Copilot; see ../../docs/AI_USAGE.md.

import os
from app import create_app


app = create_app()

if __name__ == "__main__": 
    app.run(host="0.0.0.0", port = int(os.getenv("PORT", "5000")), debug=True)
