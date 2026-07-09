# Enterprise Notification Service

A full-stack, tenant-aware microservice designed for an AI-native CRM. Built with FastAPI (Python) and React (TypeScript/Vite).

## Getting Started

### 1. Backend Setup
Navigate to the root directory and start the FastAPI server. The server uses a SQLite database that automatically seeds with the required challenge data on startup.
\`\`\`bash
uv pip install -r requirements.txt  # Or manually install fastapi, uvicorn, sqlalchemy, pytest, httpx
uv run uvicorn src.main:app --reload
\`\`\`

### 2. Frontend Setup
In a new terminal, navigate to the frontend directory and start the Vite development server.
\`\`\`bash
cd frontend
npm install
npm run dev
\`\`\`

### 3. Testing & Simulation
To prove tenant isolation, run the test suite from the root directory:
\`\`\`bash
uv run pytest tests/
\`\`\`
To simulate external CRM events triggering notifications, run the trigger script:
\`\`\`bash
uv run python trigger.py
\`\`\`