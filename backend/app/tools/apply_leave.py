
from uuid import uuid4

from app.services.json_store import read_json, write_json


def apply_leave(
    employee_id: str,
    leave_type: str,
    from_date: str,
    to_date: str,
    total_days: int,
    reason: str
):

    employees = read_json("employees.json")

    # Verify employee
    employee = next(
        (
            emp for emp in employees
            if emp["employee_id"] == employee_id
            and emp["status"] == "ACTIVE"
        ),
        None
    )

    if not employee:
        return {
            "success": False,
            "message": "Employee not found or inactive."
        }

    # Read existing applications
    applications = read_json("leave_applications.json")

    # Create application
    application = {
        "application_id": f"LEAVE-{uuid4().hex[:8].upper()}",
        "employee_id": employee_id,
        "employee_name": employee["employee_name"],
        "leave_type": leave_type,
        "from_date": from_date,
        "to_date": to_date,
        "total_days": total_days,
        "reason": reason,
        "status": "PENDING"
    }

    applications.append(application)

    # Save application
    write_json(
        "leave_applications.json",
        applications
    )

    return {
        "success": True,
        "message": "Leave application submitted successfully.",
        "application": application
    }
