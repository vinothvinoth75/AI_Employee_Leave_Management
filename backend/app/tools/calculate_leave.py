
from datetime import datetime, timedelta
from app.services.json_store import read_json


def calculate_leave_days(
    from_date: str,
    to_date: str
):

    try:
        start = datetime.strptime(
            from_date, "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            to_date, "%Y-%m-%d"
        ).date()

    except ValueError:
        return {
            "success": False,
            "message": "Invalid date format. Use YYYY-MM-DD."
        }

    if start > end:
        return {
            "success": False,
            "message": "From date cannot be after to date."
        }

    holidays = read_json("holidays.json")

    holiday_dates = {
        datetime.strptime(
            holiday["date"], "%Y-%m-%d"
        ).date()
        for holiday in holidays
    }

    working_days = []
    excluded_days = []

    current_date = start

    while current_date <= end:

        # Monday = 0, Sunday = 6
        is_weekend = current_date.weekday() >= 5
        is_holiday = current_date in holiday_dates

        if is_weekend or is_holiday:
            excluded_days.append(
                current_date.isoformat()
            )
        else:
            working_days.append(
                current_date.isoformat()
            )

        current_date += timedelta(days=1)

    return {
        "success": True,
        "from_date": from_date,
        "to_date": to_date,
        "total_calendar_days": (end - start).days + 1,
        "total_leave_days": len(working_days),
        "working_days": working_days,
        "excluded_days": excluded_days
    }
