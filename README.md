
# AI Leave Management Agent

<!-- To understand and run your project -->

An AI-powered Leave Management Agent built using Python, FastAPI, and Groq.

Employees can ask questions about their leave balances, holidays, and leave policies. They can also request leave through natural language. The AI agent selects the appropriate tools, validates the request, and asks the employee for confirmation before submitting it.

## 1. Project Features

- Check an employee's leave balance.
- View company holidays.
- Retrieve leave policies.
- Calculate working days, excluding weekends and holidays.
- Request casual, sick, or earned leave.
- Validate leave balance and policy rules.
- Ask the employee for confirmation before submitting.
- Store leave requests and applications in JSON files.
- No database required.

## 2. Architecture

The project architecture and workflow are documented here:

[View Architecture Diagram](architecture/architecture.md)

Main workflow:

1. Employee sends a message to the FastAPI backend.
2. Groq-powered AI agent understands the request.
3. The agent selects the required tool.
4. The tool reads the relevant JSON data.
5. The agent presents the result to the employee.
6. For leave applications, the agent prepares a request.
7. The employee confirms or cancels the request.
8. The backend submits the application only after confirmation.

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API |
| Groq | AI model |
| Pydantic | Request validation |
| JSON | Data storage |
| Uvicorn | API server |

## 4. Project Structure

```text
AI-Leave-Management-Agent/
│
├── architecture/
│   └── architecture.md
│
├── backend/
│   ├── app/
│   │   ├── agents/
│   │   │   └── leave_agent.py
│   │   │
│   │   ├── tools/
│   │   │   ├── leave_balance.py
│   │   │   ├── holiday.py
│   │   │   ├── leave_policy.py
│   │   │   ├── calculate_leave.py
│   │   │   ├── apply_leave.py
│   │   │   └── leave_request.py
│   │   │
│   │   ├── services/
│   │   │   └── json_store.py
│   │   │
│   │   ├── data/
│   │   │   ├── employees.json
│   │   │   ├── leave_balances.json
│   │   │   ├── holidays.json
│   │   │   ├── leave_policy.json
│   │   │   ├── leave_applications.json
│   │   │   └── pending_leave_requests.json
│   │   │
│   │   └── main.py
│   │
│   ├── .env
│   ├── requirements.txt
│
└── README.md
```

## 5. Installation

### Step 1: Clone or open the project

Open the backend folder in your terminal:

```powershell
cd E:\AI-Projects\AI-Leave-Management-Agent\backend
```

### Step 2: Create a virtual environment

```powershell
python -m venv venv
```

### Step 3: Activate the virtual environment

```powershell
.\venv\Scripts\Activate
```

### Step 4: Install dependencies

```powershell
pip install -r requirements.txt
```

## 6. Environment Configuration

Create a `.env` file inside the backend folder.

```env
GROQ_API_KEY=your_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
```

Get your API key from:

https://console.groq.com/

Never commit your `.env` file or expose your API key publicly.

## 7. Run the Application

Make sure your terminal is inside the backend folder and your virtual environment is activated.

Run:

```powershell
uvicorn app.main:app --reload
```

The API will run at:

http://127.0.0.1:8000

### Swagger API Documentation

Open:

http://127.0.0.1:8000/docs

You can test the APIs directly through Swagger UI.

## 8. API Endpoints

### GET /

Checks whether the application is running.

### GET /health

Checks backend health.

### POST /chat

Sends an employee message to the AI agent.

Example request:

```json
{
  "employee_id": "EMP001",
  "message": "Show me all my leave balances."
}
```

Example leave request message:

```json
{
  "employee_id": "EMP001",
  "message": "I want to apply for casual leave from 2026-12-10 to 2026-12-11 because of personal work."
}
```

The agent checks the employee's balance and leave policy, calculates working days, and prepares a pending request.

It should then ask the employee for confirmation.

### POST /leave/confirm

Confirms or cancels a prepared leave request.

Example confirmation:

```json
{
  "employee_id": "EMP001",
  "request_id": "YOUR_REQUEST_ID",
  "confirm": true
}
```

Example cancellation:

```json
{
  "employee_id": "EMP001",
  "request_id": "YOUR_REQUEST_ID",
  "confirm": false
}
```

Replace `YOUR_REQUEST_ID` with the actual request ID returned by the prepared leave request.

## 9. JSON Data Files

All application data is stored in JSON files inside `backend/app/data/`.

| File | Purpose |
|---|---|
| employees.json | Employee information |
| leave_balances.json | Available leave balances |
| holidays.json | Company and public holidays |
| leave_policy.json | Leave rules and policies |
| pending_leave_requests.json | Requests waiting for confirmation |
| leave_applications.json | Submitted leave applications |


You can also test the API using Swagger:

1. Start the FastAPI server.
2. Open `/docs`.
3. Test `POST /chat`.
4. Check the prepared request and copy its request ID.
5. Test `POST /leave/confirm` with `confirm: true`.
6. Check `leave_applications.json`.
7. Repeat with `confirm: false` to test cancellation.

## 10. Important Business Rules

- Only active employees can request leave.
- Leave types are Casual Leave, Sick Leave, and Earned Leave.
- Leave requests must have a valid date range and reason.
- Weekends and configured holidays are excluded from working-day calculations.
- Leave balance must be sufficient.
- Leave policy rules must be satisfied.
- Employee confirmation is required before submission.
- Submitted applications are initially marked as `PENDING`; this does not mean they are approved.

## 11. Current Project Limitations

This is a learning/demo project, not a production-ready HR system.

- JSON files are used instead of a database.
- Employee identity is supplied in API requests; authentication is not implemented.
- Concurrent JSON file writes are not protected.
- An approval workflow is not implemented.
- Leave balances are not automatically deducted.
- Overlapping leave requests are not yet checked.
- The working week is currently assumed to be Monday through Friday.

These features can be added in future versions.

## 12. Future Enhancements

- Employee authentication and role-based access.
- HR/admin leave approval workflow.
- Automatic leave balance deduction after approval.
- Overlapping leave request validation.
- Email notifications.
- Employee leave history.
- React or Angular frontend.
- Database integration when required.
- Audit logs and reporting.

---

**Project:** AI Leave Management Agent  
**Backend:** Python + FastAPI  
**AI Model:** Groq  
**Storage:** JSON files
