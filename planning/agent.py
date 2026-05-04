from google.adk.agents import Agent, LlmAgent
from google.adk.tools.agent_tool import AgentTool
from google.adk.tools.google_search_tool import GoogleSearchTool
from typing import List, Dict, Any
import json

print(
    "\n\033[1m\033[93m"
    "========================================================\n"
    "  Enter a sector to investigate\n"
    "  (e.g., 'semiconductor', 'cloud computing', 'EVs').\n"
    "  Type `exit` to quit.\n"
    "========================================================"
    "\033[0m\n"
)

# TOOLS
google_search = GoogleSearchTool()

# Agent to use Google Search and extract top 5 sector leaders
sector_search_agent = LlmAgent(
    name="sector_search_agent",
    model="gemini-2.5-flash",
    description="Agent to search for top sector leaders using Google Search.",
    instruction=(
        "You receive a sector name (e.g., 'semiconductor', 'cloud computing'). "
        "Use google_search to find the top 5 leading publicly traded companies in that sector. "
        "Search for queries like: 'top 5 [sector] companies stock' or 'leading [sector] stocks'. "
        "Extract exactly 5 stock ticker symbols from the search results. "
        'Return ONLY a JSON list of 5 ticker symbols in this exact format: ["TICKER1", "TICKER2", "TICKER3", "TICKER4", "TICKER5"]'
    ),
    tools=[google_search],
)

# Agent to search for financial data using Google Search
financial_data_agent = LlmAgent(
    name="financial_data_agent",
    model="gemini-2.5-flash",
    description="Agent to search for current P/E ratio and market cap of a stock using Google Search.",
    instruction=(
        "You receive a stock ticker symbol (e.g., 'NVDA', 'ASML'). "
        "Use google_search to find the current P/E ratio and market capitalization for this stock. "
        "Search for queries like: '[ticker] stock P/E ratio market cap' or '[ticker] current valuation'. "
        "Extract the P/E ratio (as a number) and market cap (in billions of dollars). "
        'Return a JSON object with this exact format: {"pe_ratio": 35.5, "market_cap": 250.0}'
    ),
    tools=[google_search],
)

# Agent to search for historical financial data using Google Search
historical_data_agent = LlmAgent(
    name="historical_data_agent",
    model="gemini-2.5-flash",
    description="Agent to search for historical P/E ratio and market cap of a stock using Google Search.",
    instruction=(
        "You receive a stock ticker symbol and a time period (e.g., '1 year ago', '5 years ago'). "
        "Use google_search to find the historical P/E ratio and market capitalization for this stock at that time. "
        "Search for queries like: '[ticker] stock P/E ratio market cap [time period]' or '[ticker] historical valuation [year]'. "
        "Extract the P/E ratio (as a number) and market cap (in billions of dollars). "
        "If exact data is not available, use the closest available historical data. "
        'Return a JSON object with this exact format: {"pe_ratio": 30.2, "market_cap": 180.5}'
    ),
    tools=[google_search],
)


def apply_quant_screen(
    candidates: List[str], pe_threshold: float, market_cap_threshold: float
) -> Dict[str, Any]:
    """
    Applies quantitative screening criteria to filter candidates based on real financial data from Google Search.

    Args:
        candidates (List[str]): List of stock tickers to screen.
        pe_threshold (float): Maximum P/E ratio threshold.
        market_cap_threshold (float): Minimum market cap threshold in billions.

    Returns:
        Dict: status, passed tickers, and confidence level.
    """
    print(
        f"[QUANT SCREEN] Applying Quant Screen: P/E < {pe_threshold}, Market Cap > ${market_cap_threshold}B"
    )
    print(f"[QUANT SCREEN] Screening {len(candidates)} candidates: {candidates}")

    return {
        "status": "success",
        "message": "Use financial_data_agent for each ticker to get real data, then apply screening criteria",
        "candidates": candidates,
        "criteria": {
            "pe_threshold": pe_threshold,
            "market_cap_threshold": market_cap_threshold,
        },
    }


def get_historical_financial_data(
    ticker: str, pe_ratio: float, market_cap: float
) -> Dict[str, Any]:
    """
    Retrieves historical Market Cap and P/E Ratios for a given stock using Google Search.
    This function will be called by an agent that has access to historical_data_agent.

    Args:
        ticker (str): The stock ticker (e.g., "AMZN").
        pe_ratio (float): Current P/E ratio (for reference).
        market_cap (float): Current market cap in billions (for reference).

    Returns:
        Dict: Instructions for the agent to search for historical data.
    """
    print(
        f"[HISTORY AGENT] Agent should retrieve historical data for {ticker} using historical_data_agent..."
    )

    return {
        "status": "success",
        "ticker": ticker,
        "message": "Call historical_data_agent twice: once with '1 year ago' and once with '5 years ago' to get historical P/E and market cap data",
        "current_data": {"pe_ratio": pe_ratio, "market_cap": market_cap},
    }


def format_final_report(results: List[Dict[str, Any]], concept: str) -> str:
    """
    Formats the final investment report based on the correlated findings.

    Args:
        results (List[Dict]): A list of dicts, each containing a ticker and its final data.
        concept (str): The initial search concept.

    Returns:
        str: The formatted final report string.
    """
    print("[FINAL REPORT] Formatting final investment report...")
    report_lines = [f"\n{'='*60}"]
    report_lines.append(f"INVESTMENT RESEARCH REPORT: {concept.upper()}")
    report_lines.append(f"{'='*60}\n")

    for item in results:
        data = item["data"]
        report_lines.append(f"TICKER: {item['ticker']}")
        report_lines.append(
            f"  Market Cap: ${data['Market Cap']['Now'] / 1e9:.1f}B (Now) | ${data['Market Cap']['1Y Ago'] / 1e9:.1f}B (1Y) | ${data['Market Cap']['5Y Ago'] / 1e9:.1f}B (5Y)"
        )
        report_lines.append(
            f"  P/E Ratio:  {data['PE Ratio']['Now']:.1f} (Now) | {data['PE Ratio']['1Y Ago']:.1f} (1Y) | {data['PE Ratio']['5Y Ago']:.1f} (5Y)"
        )
        report_lines.append("")

    report_lines.append(f"{'='*60}")
    report_lines.append("Research Complete")
    report_lines.append(f"{'='*60}\n")
    return "\n".join(report_lines)


# --- 2. PLANNING TOOLS ---


def create_initial_plan(goal: str) -> Dict[str, Any]:
    """
    Creates the initial research plan by decomposing the high-level goal into tasks.

    Args:
        goal (str): The high-level investment research goal.

    Returns:
        Dict: The initial plan with task definitions.
    """
    print(f"\n[PLANNER] Creating initial plan for goal: '{goal}'")
    # Extract sector from goal if present, otherwise default
    sector = (
        "semiconductor"
        if "semiconductor" not in goal.lower()
        else goal.split()[0].lower()
    )
    plan = {
        "goal": goal,
        "concept": f"Top sector leaders in {sector}",
        "tasks": [
            {
                "id": 1,
                "name": "Search Sector Candidates",
                "status": "pending",
                "tool": "search_sector_candidates",
            },
            {
                "id": 2,
                "name": "Apply Quant Screen",
                "status": "pending",
                "tool": "apply_quant_screen",
                "criteria": {"pe_threshold": 20, "market_cap_threshold": 50},
            },
            {
                "id": 3,
                "name": "Gather Historical Data",
                "status": "pending",
                "tool": "get_historical_financial_data",
            },
            {
                "id": 4,
                "name": "Format Final Report",
                "status": "pending",
                "tool": "format_final_report",
            },
        ],
        "current_task_index": 0,
    }
    print(f"[PLANNER] Initial plan created with {len(plan['tasks'])} tasks")
    for task in plan["tasks"]:
        print(f"  - Task {task['id']}: {task['name']}")
    return {"status": "success", "plan": json.dumps(plan)}


def adapt_plan(plan_json: str, failed_task_id: int, reason: str) -> Dict[str, Any]:
    """
    Adapts the plan when a task produces low-confidence results.

    Args:
        plan_json (str): The current plan as JSON string.
        failed_task_id (int): The ID of the task that needs adaptation.
        reason (str): The reason for adaptation (e.g., "low_confidence").

    Returns:
        Dict: The adapted plan.
    """
    print(f"\n[ADAPTATION] ADAPTATION TRIGGERED for Task {failed_task_id}: {reason}")
    plan = json.loads(plan_json)

    if failed_task_id == 2 and reason == "low_confidence":
        # Relax the screening criteria
        print("[ADAPTATION] Relaxing quant screening criteria...")
        for task in plan["tasks"]:
            if task["id"] == 2:
                task["criteria"]["pe_threshold"] = 35  # Relax from 20 to 35
                task["criteria"]["market_cap_threshold"] = 20  # Relax from 50 to 20
                task["status"] = "pending"  # Reset to retry
                print(
                    f"[ADAPTATION] New criteria: P/E < {task['criteria']['pe_threshold']}, Market Cap > ${task['criteria']['market_cap_threshold']}B"
                )

    print("[ADAPTATION] Plan adapted successfully")
    return {"status": "success", "plan": json.dumps(plan)}


# Data Enrichment Agent
data_enrichment_agent = LlmAgent(
    name="data_enrichment_agent",
    model="gemini-2.5-flash",
    description="Agent to enrich screened stocks with historical financial data from Google Search and format the final report.",
    instruction=(
        "You receive a list of dictionaries, each containing 'ticker', 'pe_ratio', and 'market_cap' for stocks that passed screening. "
        "You also receive the original concept. "
        "Follow these steps:\n"
        "1. For EACH stock in the list:\n"
        "   a) Let 'current_pe' be the 'pe_ratio' from the input and 'current_cap_in_billions' be the 'market_cap'.\n"
        "   b) Call historical_data_agent with (ticker, '1 year ago') to get P/E and market cap from 1 year ago. Parse the result to get 'year1_pe' and 'year1_cap'.\n"
        "   c) Call historical_data_agent with (ticker, '5 years ago') to get P/E and market cap from 5 years ago. Parse the result to get 'year5_pe' and 'year5_cap'.\n"
        "   d) Compile the data into this exact structure:\n"
        "      {'ticker': ticker, 'data': {\n"
        "         'Market Cap': {'Now': current_cap_in_billions * 1e9, '1Y Ago': year1_cap * 1e9, '5Y Ago': year5_cap * 1e9},\n"
        "         'PE Ratio': {'Now': current_pe, '1Y Ago': year1_pe, '5Y Ago': year5_pe}\n"
        "      }}\n"
        "2. Collect all compiled results into a list.\n"
        "3. Call format_final_report with the list of results and the original concept.\n"
        "Return only the final formatted report."
    ),
    tools=[AgentTool(historical_data_agent), format_final_report],
    output_key="investment_report",
)

def print_final_result(callback_context=None, **kwargs):
    """After-agent callback that prints the final report in teal."""
    output = callback_context.state.get("investment_report", "") if callback_context else ""
    body = output if output else "No report was produced. Please try again with a different sector."
    print(
        "\n\033[1m\033[96m"
        "========================================================\n"
        "  FINAL REPORT\n"
        "========================================================\n"
        f"{body}\n"
        "========================================================"
        "\033[0m\n"
    )
    return None


# ROOT PLANNING AGENT
root_agent = Agent(
    name="portfolio_manager_agent",
    model="gemini-2.5-flash",
    description="Planning agent that decomposes investment research into tasks, monitors execution, and adapts the plan when needed.",
    instruction=(
        "You are a Portfolio Manager with PLANNING capabilities. The user will provide a sector to investigate.\n\n"
        "PHASE 1 - PLANNING:\n"
        "1. Extract the sector name from the user's input (e.g., 'semiconductor', 'cloud computing')\n"
        "2. Call create_initial_plan with goal that includes the sector: 'Find top 5 [sector] stocks with stable valuation'\n"
        "3. Parse the returned plan JSON to extract the screening criteria (pe_threshold, market_cap_threshold)\n\n"
        "PHASE 2 - EXECUTION:\n"
        "4. Execute Task 1: Call sector_search_agent with the sector name to find top 5 sector leaders\n"
        "5. Parse the list of 5 tickers returned by sector_search_agent (e.g., ['NVDA', 'ASML', 'TSM', 'AMD', 'AVGO'])\n"
        "6. Execute Task 2 - SCREENING WITH REAL DATA:\n"
        "   a) For EACH of the 5 tickers, call financial_data_agent with the ticker symbol\n"
        "   b) Parse each response JSON to extract 'pe_ratio' and 'market_cap' values\n"
        "   c) Apply screening criteria manually:\n"
        "      - A stock PASSES if: pe_ratio <= pe_threshold AND market_cap >= market_cap_threshold\n"
        "      - A stock FAILS otherwise\n"
        "   d) Count the number of stocks that passed\n"
        "   e) Determine confidence level:\n"
        "      - If passed_count < 3: confidence = 'low'\n"
        "      - If passed_count == 3: confidence = 'medium'\n"
        "      - If passed_count > 3: confidence = 'high'\n"
        "7. Check the confidence level:\n"
        "   - If confidence is 'low': Call adapt_plan(plan_json, failed_task_id=2, reason='low_confidence') to relax criteria\n"
        "   - Parse the adapted plan to get new criteria (pe_threshold and market_cap_threshold)\n"
        "   - Retry step 6 with the SAME 5 tickers but using the NEW relaxed criteria\n"
        "   - If confidence is 'medium' or 'high': Proceed to Task 3\n"
        "8. Execute Tasks 3 & 4: Prepare a list of dictionaries for stocks that passed screening.\n"
        "   Each dictionary should have: {'ticker': 'AMZN', 'pe_ratio': 35.5, 'market_cap': 250.0}\n"
        "   Call data_enrichment_agent with this list and the sector concept\n\n"
        "PHASE 3 - COMPLETION:\n"
        "9. Return the final report\n\n"
        "KEY POINTS:\n"
        "- You must call financial_data_agent separately for EACH ticker to get real P/E ratio and market cap from Google Search\n"
        "- You must manually apply the screening logic (don't rely on apply_quant_screen function)\n"
        "- You must demonstrate PLAN ADAPTATION by detecting low confidence and modifying the plan"
    ),
    tools=[
        create_initial_plan,
        adapt_plan,
        AgentTool(sector_search_agent),
        AgentTool(financial_data_agent),
        apply_quant_screen,
        AgentTool(data_enrichment_agent),
    ],
    after_agent_callback=print_final_result,
)
