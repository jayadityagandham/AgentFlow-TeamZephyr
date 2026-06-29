# AgentFlow AI

## Team Details
- **Team Name:** Team Zephyr
- **Team Members:**
  - G. Jayaditya (23071A67E8) - CSE - DS
  - S. Vishwaksen (23071A67H6) - CSE - DS
  - S. V. Pranav Reddy (23071A67H8) - CSE - DS

## Project Overview
AgentFlow is an autonomous, multi-agent AI platform designed to streamline B2B sales discovery and outreach. Given an objective and an Ideal Customer Profile (ICP), a team of specialized AI agents autonomously searches for business triggers (like funding or hiring), qualifies companies, enriches data, discovers key decision-makers, and drafts hyper-personalized outreach emails. It features a Human-in-the-Loop (HITL) approval step to guarantee quality before finalizing the outreach campaign.

## GitHub Repository Link
[Insert GitHub Link Here]

## Setup Instructions

### Prerequisites
- Node.js (v18+)
- Python (v3.10+)

### Backend Setup
1. Open a terminal and navigate to the `backend` directory.
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On Mac/Linux:
   source venv/bin/activate
   ```
3. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Set your environment variables for the LLMs (e.g., `GEMINI_API_KEY` or `GROQ_API_KEY`) in a `.env` file or export them.
5. Start the backend server:
   ```bash
   uvicorn app.main:app --reload
   ```
   The backend will run on `http://127.0.0.1:8000`.

### Frontend Setup
1. Open a new terminal and navigate to the `frontend` directory.
2. Install the required npm packages:
   ```bash
   npm install
   ```
3. Start the development server:
   ```bash
   npm run dev
   ```
4. Open your browser and navigate to `http://localhost:3000`.

## Any Additional Notes
- The application uses mock data as fallbacks if API keys are not provided. 
- Ensure that port 8000 (Backend) and port 3000 (Frontend) are available before starting the servers.
