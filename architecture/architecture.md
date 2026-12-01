
# AI Leave Management Agent – Architecture

<!-- To Understand How This project works. -->

## 1. Project Overview

This project is an AI-powered Employee Leave Management Agent
built using Python, FastAPI, Groq and JSON files.

Employees can ask questions about their leave balance,
company holidays and leave policies.

The AI agent selects the appropriate tools to retrieve information.

Employees can also prepare leave applications.
The backend validates the request and asks the employee
for confirmation before submitting it.

No database is used. JSON files store project data.

## 2. System Architecture

```mermaid
flowchart TD
    A["Employee"] --> B["FastAPI Backend"]
    B --> C["Chat API /chat"]
    C --> D["Groq AI Leave Agent"]

    D --> E["Tool Selection"]

    E --> F["Leave Balance Tool"]
    E --> G["Holiday Tool"]
    E --> H["Leave Policy Tool"]
    E --> I["Calculate Leave Days Tool"]
    E --> J["Prepare Leave Request Tool"]

    F --> K["JSON Data Files"]
    G --> K
    H --> K
    I --> K
    J --> K

    K --> L["Tool Results"]
    L --> D
    D --> M["AI Response"]
    M --> A

    J --> N["Pending Leave Requests JSON"]
    N --> O["Employee Confirmation"]

    O --> P["POST /leave/confirm"]

    P --> Q{"Employee Confirms?"}

    Q -->|Yes| R["Backend Validation"]
    R --> S["Leave Applications JSON"]
    S --> T["Application Status: PENDING"]

    Q -->|No| U["Draft Status: CANCELLED"]
```

## 3. Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| AI Model Provider | Groq |
| LLM | openai/gpt-oss-120b |
| Tool Calling | Groq Function Calling |
| Data Storage | JSON files |
| API Testing | Swagger UI |
| Environment | Python Virtual Environment |

## 4. Project Components

### FastAPI

Receives employee requests and exposes API endpoints.

### Groq AI Agent

Understands employee questions and decides which tools to call.

### Tools

- check_leave_balance
- check_holidays
- check_all_holidays
- get_leave_policy
- calculate_leave_days
- prepare_leave_request

### JSON Storage

Stores employee information, leave balances,
holidays, policies, pending requests and applications.

## 5. Leave Application Workflow

1. Employee sends a leave request.
2. FastAPI passes the message to the AI agent.
3. AI collects leave type, dates and reason.
4. AI calls prepare_leave_request.
5. Backend validates leave balance and policy.
6. Backend calculates working days.
7. Backend saves a pending draft.
8. AI displays the leave summary.
9. Employee confirms or declines.
10. Backend processes the confirmation.
11. Confirmed requests are saved as PENDING applications.
12. Declined requests are marked CANCELLED.

## 6. API Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | / | API welcome message |
| GET | /health | Health check |
| POST | /chat | Chat with AI agent |
| POST | /leave/confirm | Confirm or cancel a leave draft |

## 7. Data Files

| File | Purpose |
|---|---|
| employees.json | Employee information |
| leave_balances.json | Employee leave balances |
| holidays.json | Company holidays |
| leave_policy.json | Leave rules |
| pending_leave_requests.json | Draft leave requests |
| leave_applications.json | Submitted leave applications |

## 8. Important Design Principle

The AI agent does not directly submit or approve leave.

The backend controls validation and submission.
Employee confirmation is required before an application
is created.

A submitted application has PENDING status.
It does not mean the leave is approved.
```
