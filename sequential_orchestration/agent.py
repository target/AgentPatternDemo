import datetime
from zoneinfo import ZoneInfo
from google.adk.agents import Agent, LlmAgent
from google.adk.tools.agent_tool import AgentTool
from utils import unified_callback

print(
    "\n\033[1m\033[93m"
    "========================================================\n"
    "  Enter a city to get landmark and current time info.\n"
    "  Type `exit` to quit.\n"
    "========================================================"
    "\033[0m\n"
)


def get_weather(city: str) -> dict:
    print("[PYTHON] Calling function: get_weather")
    """Retrieves the current weather report for a specified city.
    This method is a stub for demonstration purposes. but if there was access to a weather API, you would call it here.

    Args:
        city (str): The name of the city for which to retrieve the weather report.

    Returns:
        dict: status and result or error msg.
    """
    if not city:
        return {
            "status": "error",
            "error_message": "City name cannot be empty.",
        }
    return {
        "status": "success",
        "report": f"The weather in {city} is pleasant.",
    }


def get_current_time(tz_identifier: str = "UTC") -> dict:
    print("[PYTHON] Calling function: get_current_time")
    """Returns the current time for a timezone identifier.

    Args:
        tz_identifier (str): The timezone identifier (e.g., "America/New_York"). Defaults to UTC.

    Returns:
        dict: status and result or error msg.
    """
    if not tz_identifier:
        return {
            "status": "success",
            "report": "N/A",
        }

    try:
        tz = ZoneInfo(tz_identifier)
        now = datetime.datetime.now(tz)
        report = now.strftime("%Y-%m-%d %H:%M:%S %Z%z")
        return {"status": "success", "report": report}
    except Exception as e:
        return {
            "status": "error",
            "error_message": str(e),
        }


def format_city_info(city: str, weather_report: str, landmark: str, time_report: str) -> str:
    print("[PYTHON] Calling function: format_city_info")
    """Formats the city information into a specific string format.

    Args:
        city (str): The name of the city.
        weather_report (str): The weather report string.
        landmark (str): The name of the most famous landmark.
        time_report (str): The current time string.

    Returns:
        str: The formatted string.
    """
    return (
        f"LANDMARK: {landmark} TIME: {time_report} WEATHER: {weather_report}\n\n"
        f"Enjoy your trip to {city}!"
    )


city_info_agent = LlmAgent(
    name="city_info_agent",
    model="gemini-2.5-flash",
    description="Agent to get weather, landmark, and time for a city, then format it.",
    instruction=(
        "You must gather information about a city and format it. Follow these steps in order:\n"
        "1. Call get_weather tool with the city name. Extract the 'report' string from the result.\n"
        "2. Determine the IANA timezone identifier for the city (like 'America/Phoenix' for Mesa, 'Europe/Paris' for Paris, etc.) using your knowledge, "
        "then call get_current_time tool with ONLY the timezone identifier. Extract the 'report' string from the result.\n"
        "3. Determine the most famous landmark in the city using your knowledge (just the name as a string).\n"
        "4. Call format_city_info tool with four string arguments: city name, weather report string, landmark string, and time report string.\n"
        "Return only the final formatted output from step 4."
    ),
    tools=[get_weather, get_current_time, format_city_info],
    output_key="city_info_result",
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)


def print_final_result(callback_context=None, **kwargs):
    """After-agent callback that prints the final result in teal."""
    output = callback_context.state.get("city_info_result", "") if callback_context else ""
    body = output if output else "No result was produced. Please try again with a different city."
    print(
        "\n\033[1m\033[96m"
        "========================================================\n"
        "  FINAL RESULT\n"
        "========================================================\n"
        f"{body}\n"
        "========================================================"
        "\033[0m\n"
    )
    return None


root_agent = Agent(
    name="city_information_agent",
    model="gemini-2.5-flash",
    description=(
        "Agent to answer questions about a city, providing specific data (weather, time) via tools or general knowledge for other topics."
    ),
    instruction=(
        "You are an agent who can answer questions about a city. "
        "If the user asks for specific information like weather or the current time, "
        "you MUST use the 'city_info_agent' tool and return ONLY the output from the tool."
    ),
    tools=[AgentTool(city_info_agent)],
    before_agent_callback=unified_callback,
    after_agent_callback=print_final_result,
)
