
from datetime import datetime
from app.services.json_store import read_json


def check_holidays(
    from_date: str = None,
    to_date: str = None
):

    holidays = read_json("holidays.json")

    # Return all holidays if dates are not provided
    if not from_date and not to_date:
        return {
            "success": True,
            "holidays": holidays
        }

    try:
        start = datetime.strptime(
            from_date, "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            to_date, "%Y-%m-%d"
        ).date()

    except (ValueError, TypeError):
        return {
            "success": False,
            "message": "Provide dates in YYYY-MM-DD format."
        }

    if start > end:
        return {
            "success": False,
            "message": "From date cannot be after to date."
        }

    filtered_holidays = [
        holiday for holiday in holidays
        if start <= datetime.strptime(
            holiday["date"], "%Y-%m-%d"
        ).date() <= end
    ]

    return {
        "success": True,
        "holidays": filtered_holidays,
        "total_holidays": len(filtered_holidays)
    }
