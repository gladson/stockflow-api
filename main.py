"""Entry point for the Inventory Manager API.

Run with:
    uv run python main.py
    or
    fastapi dev main.py
"""

import uvicorn
from inventory.infrastructure.web.app import create_app

app = create_app()

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
