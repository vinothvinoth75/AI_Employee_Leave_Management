
from app.services.json_store import read_json


def check_leave_balance(employee_id: str, leave_type: str = None):

    # Read employee information
    employees = read_json("employees.json")

    # Read leave balances
    balances = read_json("leave_balances.json")

    # Find employee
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

    # Find employee balance
    balance = next(
        (
            item for item in balances
            if item["employee_id"] == employee_id
        ),
        None
    )

    if not balance:
        return {
            "success": False,
            "message": "Leave balance not found."
        }

    # Return all balances
    if not leave_type:
        return {
            "success": True,
            "employee_name": employee["employee_name"],
            "leave_balances": {
                "casual_leave": balance["casual_leave"],
                "sick_leave": balance["sick_leave"],
                "earned_leave": balance["earned_leave"]
            }
        }

    # Validate leave type
    if leave_type not in [
        "casual_leave",
        "sick_leave",
        "earned_leave"
    ]:
        return {
            "success": False,
            "message": "Invalid leave type."
        }

    return {
        "success": True,
        "employee_name": employee["employee_name"],
        "leave_type": leave_type,
        "available_balance": balance[leave_type]
    }
