
from app.services.json_store import read_json


def get_leave_policy(leave_type: str = None):

    policies = read_json("leave_policy.json")

    # Return all policies
    if not leave_type:
        return {
            "success": True,
            "policies": policies
        }

    # Validate leave type
    if leave_type not in policies:
        return {
            "success": False,
            "message": "Invalid leave type."
        }

    return {
        "success": True,
        "leave_type": leave_type,
        "policy": policies[leave_type]
    }
