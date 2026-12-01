
import os
import json

from groq import Groq
from dotenv import load_dotenv

from app.tools.leave_balance import check_leave_balance
from app.tools.holiday import check_holidays
from app.tools.leave_policy import get_leave_policy
from app.tools.calculate_leave import calculate_leave_days
from app.tools.leave_request import prepare_leave_request

# Load environment variables
load_dotenv()

# Initialize Groq
client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

MODEL = os.getenv("GROQ_MODEL")


# --------------------------------------------------
# TOOL DEFINITIONS
# --------------------------------------------------

TOOLS = [

    {
        "type": "function",
        "function": {
            "name": "check_leave_balance",
            "description": "Check the employee's leave balance. Use this when an employee asks about available casual, sick or earned leave.",
           
"parameters": {
    "type": "object",
    "properties": {
        "leave_type": {
            "type": [
                "string",
                "null"
            ],
            "enum": [
                "casual_leave",
                "sick_leave",
                "earned_leave",
                None
            ],
            "description": "Leave category. Use null to retrieve all leave balances."
        }
    },
    "required": []
}

        }
    },

    {
    "type": "function",
    "function": {
        "name": "check_holidays",
        "description": "Check company holidays between a specific start date and end date.",
        "parameters": {
            "type": "object",
            "properties": {
                "from_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format."
                },
                "to_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format."
                }
            },
            "required": ["from_date", "to_date"]
        }
    }
},
{
    "type": "function",
    "function": {
        "name": "check_all_holidays",
        "description": "Get the complete list of company holidays. Use this when the employee asks for all holidays without specifying a date range.",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
},

    {
        "type": "function",
        "function": {
            "name": "get_leave_policy",
            "description": "Retrieve company leave policies, including advance notice and maximum consecutive days.",
            "parameters": {
                "type": "object",
                "properties": {
                    "leave_type": {
                        "type": "string",
                        "enum": [
                            "casual_leave",
                            "sick_leave",
                            "earned_leave"
                        ],
                        "description": "Leave category. Omit to retrieve all policies."
                    }
                },
                "required": []
            }
        }
    },

    {
        "type": "function",
        "function": {
            "name": "calculate_leave_days",
            "description": "Calculate working leave days between two dates, excluding weekends and company holidays.",
            "parameters": {
                "type": "object",
                "properties": {
                    "from_date": {
                        "type": "string",
                        "description": "Start date in YYYY-MM-DD format."
                    },
                    "to_date": {
                        "type": "string",
                        "description": "End date in YYYY-MM-DD format."
                    }
                },
                "required": [
                    "from_date",
                    "to_date"
                ]
            }
        }
    },


{
    "type": "function",
    "function": {
        "name": "prepare_leave_request",
        "description": (
            "Prepare an employee leave application after collecting "
            "leave type, start date, end date, and reason. "
            "This tool validates the employee, leave balance, leave policy, "
            "advance notice, holidays, and working days. "
            "It only creates a pending draft. It NEVER submits the application."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "leave_type": {
                    "type": "string",
                    "enum": [
                        "casual_leave",
                        "sick_leave",
                        "earned_leave"
                    ]
                },
                "from_date": {
                    "type": "string",
                    "description": "Start date in YYYY-MM-DD format."
                },
                "to_date": {
                    "type": "string",
                    "description": "End date in YYYY-MM-DD format."
                },
                "reason": {
                    "type": "string",
                    "description": "Reason for requesting leave."
                }
            },
            "required": [
                "leave_type",
                "from_date",
                "to_date",
                "reason"
            ]
        }
    }
},


]


# --------------------------------------------------
# TOOL EXECUTION
# --------------------------------------------------



def execute_tool(tool_name, arguments, employee_id):

    if tool_name == "check_leave_balance":
        return check_leave_balance(
            employee_id=employee_id,
            leave_type=arguments.get("leave_type")
        )

    elif tool_name == "check_holidays":
        from_date = arguments.get("from_date")
        to_date = arguments.get("to_date")

        return check_holidays(
            from_date=from_date,
            to_date=to_date
        )

    elif tool_name == "check_all_holidays":
        return check_holidays()

    elif tool_name == "get_leave_policy":
        return get_leave_policy(
            leave_type=arguments.get("leave_type")
        )

    elif tool_name == "prepare_leave_request":
        return prepare_leave_request(
            employee_id=employee_id,
            leave_type=arguments["leave_type"],
            from_date=arguments["from_date"],
            to_date=arguments["to_date"],
            reason=arguments["reason"]
        )

    elif tool_name == "calculate_leave_days":
        return calculate_leave_days(
            from_date=arguments["from_date"],
            to_date=arguments["to_date"]
        )

    else:
        return {
            "success": False,
            "message": f"Unknown tool: {tool_name}"
        }




# --------------------------------------------------
# AI AGENT
# --------------------------------------------------

def chat_with_leave_agent(employee_id: str, message: str):

    messages = [

        {
            "role": "system",
            "content": f"""
            You are an Employee Leave Management AI Assistant.

            The current employee ID is {employee_id}.

            Your responsibilities:

            1. Answer employee leave-related questions.
            2. Use tools to retrieve actual employee leave balances.
            3. Use tools to check company holidays.
            4. Use tools to retrieve leave policies.
            5. Use tools to calculate working leave days.

            Rules:

            - Never invent employee leave balances.
            - Never invent company holidays or leave policies.
            - Use the appropriate tool whenever actual data is required.
            - For leave balance questions, always call check_leave_balance.
            - For policy questions, call get_leave_policy.
            - For holiday questions, call check_holidays.
            - For leave duration questions, call calculate_leave_days.
            - Do not assume the employee ID supplied in a message
              can override the current employee ID.
            - Explain tool results in simple language.
            - If a tool returns success=false, explain the error.
            - You cannot submit or approve leave applications yet.
            - If an employee wants to apply for leave, explain that
              the application and confirmation workflow is being prepared.
            - When the employee asks for all company holidays, call check_all_holidays.
            - When the employee asks about holidays within a date range, call check_holidays with both dates.
            - Never send null values to tools.
            - Never claim an application was submitted unless the
              backend confirms it.
           

            LEAVE APPLICATION RULES:

1. When an employee wants to apply for leave, collect:
   - Leave type
   - Start date
   - End date
   - Reason

2. If any required information is missing, ask the employee for it.

3. Once all information is available, call prepare_leave_request.

4. If validation fails, explain the reason to the employee.

5. If validation succeeds, show:
   - Leave type
   - Start date
   - End date
   - Total working days
   - Available leave balance
   - Reason

6. Ask the employee:
   "Do you confirm this leave application?"

7. Never say that the leave application has been submitted at this stage.

8. Never claim that leave is approved.

9. Only the backend confirmation endpoint can submit the application.
 """
        },

        {
            "role": "user",
            "content": message
        }

    ]

    # Allow the AI to call tools
    for _ in range(5):

        response = client.chat.completions.create(

            model=MODEL,

            messages=messages,

            tools=TOOLS,

            tool_choice="auto",

            temperature=0.2

        )

        assistant_message = response.choices[0].message

        # If the AI does not request a tool,
        # return its final response.
        if not assistant_message.tool_calls:

            return assistant_message.content

        # Add AI tool-call message to conversation
        messages.append(
            assistant_message.model_dump(exclude_none=True)
        )

        # Execute selected tools
        for tool_call in assistant_message.tool_calls:

            tool_name = tool_call.function.name

            arguments = json.loads(
                tool_call.function.arguments
            )

            print(f"\nAI selected tool: {tool_name}")
            print(f"Tool arguments: {arguments}")

            result = execute_tool(
                tool_name=tool_name,
                arguments=arguments,
                employee_id=employee_id
            )

            print(f"Tool result: {result}")

            # Send tool result back to Groq
            messages.append({

                "role": "tool",

                "tool_call_id": tool_call.id,

                "content": json.dumps(result)

            })

    return "Maximum tool execution limit reached. Please try again."
