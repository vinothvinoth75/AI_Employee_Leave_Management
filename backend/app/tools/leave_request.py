
from datetime import date, datetime
from uuid import uuid4

from app.services.json_store import read_json, write_json
from app.tools.leave_balance import check_leave_balance
from app.tools.leave_policy import get_leave_policy
from app.tools.calculate_leave import calculate_leave_days


def prepare_leave_request(
    employee_id,
    leave_type,
    from_date,
    to_date,
    reason
):
    # 1. Validate leave type
    allowed_types = [
        "casual_leave",
        "sick_leave",
        "earned_leave"
    ]

    if leave_type not in allowed_types:
        return {
            "success": False,
            "message": "Invalid leave type."
        }

    # 2. Validate employee
    employees = read_json("employees.json")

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

    # 3. Validate reason
    if not reason or not reason.strip():
        return {
            "success": False,
            "message": "Leave reason is required."
        }

    # 4. Validate dates
    try:
        start_date = datetime.strptime(
            from_date, "%Y-%m-%d"
        ).date()

        end_date = datetime.strptime(
            to_date, "%Y-%m-%d"
        ).date()

    except (ValueError, TypeError):
        return {
            "success": False,
            "message": "Dates must use YYYY-MM-DD format."
        }

    if start_date < date.today():
        return {
            "success": False,
            "message": "Leave start date cannot be in the past."
        }

    # 5. Calculate working days
    calculation = calculate_leave_days(
        from_date=from_date,
        to_date=to_date
    )

    if not calculation.get("success"):
        return calculation

    total_days = len(calculation.get("working_days", []))

    if total_days <= 0:
        return {
            "success": False,
            "message": "No working days found in this date range."
        }

    # 6. Check leave policy
    policy_result = get_leave_policy(leave_type)

    if not policy_result.get("success"):
        return policy_result

    policy = policy_result["policy"]

    if total_days > policy["max_consecutive_days"]:
        return {
            "success": False,
            "message": (
                f"Maximum consecutive leave allowed is "
                f"{policy['max_consecutive_days']} working days."
            )
        }

    advance_days = (
        start_date - date.today()
    ).days

    if advance_days < policy["advance_notice_days"]:
        return {
            "success": False,
            "message": (
                f"This leave requires "
                f"{policy['advance_notice_days']} days advance notice."
            )
        }

    # 7. Check leave balance
    balance_result = check_leave_balance(
        employee_id=employee_id,
        leave_type=leave_type
    )

    if not balance_result.get("success"):
        return balance_result

    available_balance = balance_result["available_balance"]

    if total_days > available_balance:
        return {
            "success": False,
            "message": (
                f"Insufficient leave balance. "
                f"Available: {available_balance}, "
                f"Requested: {total_days}."
            )
        }

    # 8. Create pending request
    pending_requests = read_json(
        "pending_leave_requests.json"
    )

    request_id = str(uuid4())

    pending_request = {
        "request_id": request_id,
        "employee_id": employee_id,
        "employee_name": employee["employee_name"],
        "leave_type": leave_type,
        "from_date": from_date,
        "to_date": to_date,
        "total_days": total_days,
        "reason": reason.strip(),
        "status": "AWAITING_CONFIRMATION",
        "created_at": datetime.now().isoformat()
    }

    pending_requests.append(pending_request)

    write_json(
        "pending_leave_requests.json",
        pending_requests
    )

    return {
        "success": True,
        "message": "Leave request prepared. Employee confirmation is required.",
        "request": pending_request,
        "available_balance": available_balance
    }



def confirm_leave_request(request_id, employee_id, confirm):

    pending_requests = read_json("pending_leave_requests.json")
    applications = read_json("leave_applications.json")

    # Find the employee's pending draft
    request = next(
        (
            item for item in pending_requests
            if item["request_id"] == request_id
            and item["employee_id"] == employee_id
        ),
        None
    )

    if not request:
        return {
            "success": False,
            "message": "Leave request not found."
        }

    if request["status"] != "AWAITING_CONFIRMATION":
        return {
            "success": False,
            "message": f"Request is already {request['status']}."
        }

    # Employee declines the request
    if not confirm:
        request["status"] = "CANCELLED"
        write_json("pending_leave_requests.json", pending_requests)

        return {
            "success": True,
            "message": "Leave request cancelled."
        }

    # Recheck employee status
    employees = read_json("employees.json")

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
            "message": "Employee is not active."
        }

    # Recheck leave balance before submission
    balance_result = check_leave_balance(
        employee_id=employee_id,
        leave_type=request["leave_type"]
    )

    if not balance_result.get("success"):
        return balance_result

    if request["total_days"] > balance_result["available_balance"]:
        return {
            "success": False,
            "message": "Insufficient leave balance at confirmation time."
        }

    # Prevent duplicate submission
    existing_application = next(
        (
            item for item in applications
            if item.get("request_id") == request_id
        ),
        None
    )

    if existing_application:
        return {
            "success": False,
            "message": "This leave request has already been submitted."
        }

    # Create the actual leave application
    application_id = str(uuid4())

    application = {
        "application_id": application_id,
        "request_id": request_id,
        "employee_id": employee_id,
        "employee_name": request["employee_name"],
        "leave_type": request["leave_type"],
        "from_date": request["from_date"],
        "to_date": request["to_date"],
        "total_days": request["total_days"],
        "reason": request["reason"],
        "status": "PENDING",
        "applied_at": datetime.now().isoformat()
    }

    applications.append(application)

    write_json("leave_applications.json", applications)

    # Mark the draft as submitted
    request["status"] = "SUBMITTED"
    request["application_id"] = application_id

    write_json("pending_leave_requests.json", pending_requests)

    return {
        "success": True,
        "message": "Leave application submitted successfully. It is awaiting approval.",
        "application": application
    }
