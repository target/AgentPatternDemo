from google.adk.agents import Agent, LlmAgent
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.google_search_tool import GoogleSearchTool
from utils import unified_callback

GEMINI_MODEL = "gemini-2.5-flash"
google_search = GoogleSearchTool()
print(
    "\n\033[1m\033[93m"
    "========================================================\n"
    "  Enter a product and year to get an inflation-adjusted\n"
    "  price. Type `exit` to quit.\n"
    "========================================================"
    "\033[0m\n"
)


def get_inflation_price(price: str, year: str) -> dict:
    print("[PYTHON] Calling function: get_inflation_price")
    """Calculates inflation adjusted price for demonstration purposes.

    Args:
        price (str): The historic price of the product.
        year (str): The year of the historic price.

    Returns:
        dict: status and result or error msg.
    """
    if not price or not year:
        return {
            "status": "error",
            "error_message": "Price and year cannot be empty.",
        }
    # Validate and convert inputs before any financial calculation
    try:
        historic_price = float(price)
    except (ValueError, TypeError):
        return {
            "status": "error",
            "error_message": f"Invalid price value '{price}': must be a numeric value.",
        }

    try:
        historic_year = int(year)
    except (ValueError, TypeError):
        return {
            "status": "error",
            "error_message": f"Invalid year value '{year}': must be a whole number.",
        }

    current_year = 2026
    if historic_price <= 0:
        return {
            "status": "error",
            "error_message": f"Invalid price '{historic_price}': must be a positive number.",
        }
    if historic_year < 1900 or historic_year > current_year:
        return {
            "status": "error",
            "error_message": f"Invalid year '{historic_year}': must be between 1900 and {current_year}.",
        }

    # This is a simplified calculation for demonstration
    # A more realistic calculation would involve CPI data
    # Simple approximation: 3% average inflation per year
    inflated_price = historic_price * (1.03 ** (current_year - historic_year))
    report = f"A product costing ${historic_price:.2f} in {historic_year} would cost approximately ${inflated_price:.2f} today."

    return {
        "status": "success",
        "report": report,
    }


search_agent = LlmAgent(
    name="search_agent",
    model=GEMINI_MODEL,
    description="Agent to search for historical prices.",
    instruction=(
        "Use google_search to find the historic price for the product and year provided. "
        "Extract the numeric price (just the number, no currency symbols) and the year from the search results. "
        "Format your response as: 'Price: [price], Year: [year]'"
    ),
    tools=[google_search],
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)

inflation_agent = LlmAgent(
    name="inflation_agent",
    model=GEMINI_MODEL,
    description="Agent to calculate inflation adjusted prices.",
    instruction=(
        "Extract the price and year from the input, then call get_inflation_price with those values."
    ),
    tools=[get_inflation_price],
    output_key="inflation_result",
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)

def print_final_result(callback_context=None, **kwargs):
    """After-agent callback that prints the final result in teal."""
    output = callback_context.state.get("inflation_result", "") if callback_context else ""
    body = output if output else "No result was produced. Please try again with a different product and year."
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
    name="price_information_agent",
    model=GEMINI_MODEL,
    description="Agent to answer questions about historical prices with inflation adjustment.",
    instruction=(
        "You MUST complete BOTH steps in order:\n"
        "Step 1: Use 'search_agent' to find the historical price and year.\n"
        "Step 2: Use 'inflation_agent' to calculate the inflation-adjusted price using the results from step 1.\n"
        "Always return the final inflation calculation result from step 2."
    ),
    tools=[AgentTool(search_agent), AgentTool(inflation_agent)],
    before_agent_callback=unified_callback,
    after_agent_callback=print_final_result,
)
