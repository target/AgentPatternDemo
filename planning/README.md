# 4. Planning Pattern (Task Decomposition with Adaptation)

## Description

Breaking down a high-level investment thesis into research subtasks, assigning them to specialized agents, and dynamically adapting the quantitative criteria based on the initial screening results. Uses real Google Search for all financial data.

* **Personas:** Portfolio Manager (Planner/Orchestrator), Sector Analyst (Search), Financial Data Analyst (Current Data), Historical Data Analyst (Trends), Data Enrichment Agent (Finalizer).
* **External Resources:** Google Search API
* **Internal Resources:** Plan Creation/Adaptation Tools, Quantitative Screening Logic.
* **Workflow: Adaptive Investment Research**
    1. **root_agent**: Receives sector from user (e.g., "cloud computing") and initiates planning workflow.
    2. **root_agent**: Calls **create_initial_plan(goal)** to decompose research into 4 explicit tasks with strict screening criteria (P/E < 20, Market Cap > $50B). Stores plan as JSON.
    3. **root_agent**: Delegates Task 1 to **sector_search_agent** to find top 5 sector leaders.
       * **sector_search_agent**: Uses **google_search** to query "top 5 [sector] companies stock" and extracts 5 ticker symbols.
       * Returns: `["AMZN", "MSFT", "GOOGL", "ORCL", "CRM"]`
    4. **root_agent**: Executes Task 2 - Initial Screening with Real Data:
       * For EACH ticker, delegates to **financial_data_agent** to get current financials.
         * **financial_data_agent**: Uses **google_search** to find current P/E ratio and market cap for ticker.
         * Returns: `{"pe_ratio": 35.5, "market_cap": 250.0}`
       * **root_agent**: Applies screening criteria manually (P/E ≤ 20, Cap ≥ $50B).
       * Counts passed stocks and determines confidence level (<3 = low, 3 = medium, >3 = high).
       * **Typically results in LOW CONFIDENCE (<3 stocks pass)**
    5. **root_agent**: Detects low confidence and calls **adapt_plan(plan_json, failed_task_id=2, reason="low_confidence")** to relax criteria.
       * Plan updated: P/E < 35, Market Cap > $20B
    6. **root_agent**: Re-executes Task 2 with relaxed criteria on SAME 5 tickers (reusing financial data from step 4).
       * More stocks now pass (3-5 stocks) - **HIGH CONFIDENCE achieved**
    7. **root_agent**: Delegates Tasks 3 & 4 to **data_enrichment_agent** with list of passed stocks (ticker, pe_ratio, market_cap).
       * **data_enrichment_agent**: For EACH passed stock:
         1. Calls **historical_data_agent** with (ticker, "1 year ago") to get historical P/E and market cap.
            * **historical_data_agent**: Uses **google_search** to find historical valuation data.
            * Returns: `{"pe_ratio": 30.2, "market_cap": 180.5}`
         2. Calls **historical_data_agent** with (ticker, "5 years ago") for 5-year historical data.
            * Returns: `{"pe_ratio": 22.8, "market_cap": 95.3}`
         3. Compiles complete financial timeline: Now / 1Y Ago / 5Y Ago
       * **data_enrichment_agent**: Calls **format_final_report(results, concept)** to format investment report.
    8. **data_enrichment_agent**: Returns formatted report to **root_agent**.
    9. **root_agent**: Returns complete investment research report to user with real Google Search data throughout.

### Usage Example

```bash
(.venv) user@hostname iw25-aiagent-patterndemo % adk run planning
...
**** Enter a sector to investigate (e.g., 'semiconductor', 'cloud computing', 'electric vehicles') ****
Running agent portfolio_manager_agent, type exit to exit.
[user]: cloud computing

[PLANNER] Creating initial plan for goal: 'Find top 5 cloud computing stocks with stable valuation'
[PLANNER] Initial plan created with 4 tasks
  - Task 1: Search Sector Candidates
  - Task 2: Apply Quant Screen
  - Task 3: Gather Historical Data
  - Task 4: Format Final Report

[ADAPTATION] ADAPTATION TRIGGERED for Task 2: low_confidence
[ADAPTATION] Relaxing quant screening criteria...
[ADAPTATION] New criteria: P/E < 35, Market Cap > $20B
[ADAPTATION] Plan adapted successfully
[portfolio_manager_agent]: Here is the final report on cloud computing stocks with stable valuation:

**Sector:** Cloud Computing

**Initial Screening Criteria:**
*   P/E Ratio: <= 20
*   Market Cap: >= $50 Billion

**Initial Screening Results:**
All 5 initial candidates (AMZN, MSFT, GOOGL, ORCL, CRM) failed to meet the initial P/E ratio criteria.
*   **AMZN**: P/E Ratio 32.06
*   **MSFT**: P/E Ratio 34.93
*   **GOOGL**: P/E Ratio 31.0
*   **ORCL**: P/E Ratio 51.3
*   **CRM**: P/E Ratio 34.63

Due to a low confidence level (0 stocks passed), the screening criteria were relaxed.

**Adapted Screening Criteria:**
*   P/E Ratio: <= 35
*   Market Cap: >= $20 Billion

**Re-screening Results (with Adapted Criteria):**
After adapting the plan, 4 out of 5 stocks passed the relaxed criteria, resulting in a high confidence level.

**Top Cloud Computing Stocks with Stable Valuation:**

1.  **Amazon (AMZN)**
    *   P/E Ratio: 32.06
    *   Market Cap: $2430.0 Billion

2.  **Microsoft (MSFT)**
    *   P/E Ratio: 34.93
    *   Market Cap: $3572.0 Billion

3.  **Alphabet (GOOGL)**
    *   P/E Ratio: 31.0
    *   Market Cap: $3830.0 Billion

4.  **Salesforce (CRM)**
    *   P/E Ratio: 34.63
    *   Market Cap: $248.58 Billion

Oracle (ORCL) failed the re-screening with a P/E Ratio of 51.3.

```

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant root_agent
    participant create_initial_plan
    participant sector_search_agent
    participant GoogleSearch1 as Google Search
    participant financial_data_agent
    participant GoogleSearch2 as Google Search
    participant adapt_plan
    participant data_enrichment_agent
    participant historical_data_agent
    participant GoogleSearch3 as Google Search
    participant format_final_report

    User->>root_agent: "cloud computing"
    root_agent->>create_initial_plan: create_initial_plan(goal)
    create_initial_plan-->>root_agent: Plan JSON (4 tasks, P/E<20, Cap>$50B)
    
    Note over root_agent: Task 1: Search Sector Leaders
    root_agent->>sector_search_agent: Find top 5 sector leaders
    sector_search_agent->>GoogleSearch1: "top 5 cloud computing companies stock"
    GoogleSearch1-->>sector_search_agent: Search results
    sector_search_agent-->>root_agent: ["AMZN", "MSFT", "GOOGL", "ORCL", "CRM"]
    
    Note over root_agent: Task 2: Initial Screen (strict criteria)
    loop For each ticker
        root_agent->>financial_data_agent: Get financials for ticker
        financial_data_agent->>GoogleSearch2: "[ticker] P/E ratio market cap"
        GoogleSearch2-->>financial_data_agent: Financial data
        financial_data_agent-->>root_agent: {"pe_ratio": 35.5, "market_cap": 250.0}
    end
    Note over root_agent: Apply criteria: P/E≤20, Cap≥$50B<br/>Result: <3 stocks pass = LOW CONFIDENCE
    
    Note over root_agent: ADAPTATION TRIGGERED
    root_agent->>adapt_plan: adapt_plan(plan, task_id=2, "low_confidence")
    adapt_plan-->>root_agent: Updated Plan (P/E<35, Cap>$20B)
    
    Note over root_agent: Task 2: Re-screen (relaxed criteria)
    Note over root_agent: Reuse financial data from step 4<br/>Apply new criteria: P/E≤35, Cap≥$20B<br/>Result: 3-5 stocks pass = HIGH CONFIDENCE
    
    Note over root_agent: Tasks 3 & 4: Enrich & Format
    root_agent->>data_enrichment_agent: Passed stocks list
    loop For each passed stock
        data_enrichment_agent->>historical_data_agent: Get data (ticker, "1 year ago")
        historical_data_agent->>GoogleSearch3: "[ticker] P/E market cap 1 year ago"
        GoogleSearch3-->>historical_data_agent: Historical data
        historical_data_agent-->>data_enrichment_agent: {"pe_ratio": 30.2, "market_cap": 180.5}
        
        data_enrichment_agent->>historical_data_agent: Get data (ticker, "5 years ago")
        historical_data_agent->>GoogleSearch3: "[ticker] P/E market cap 5 years ago"
        GoogleSearch3-->>historical_data_agent: Historical data
        historical_data_agent-->>data_enrichment_agent: {"pe_ratio": 22.8, "market_cap": 95.3}
    end
    
    data_enrichment_agent->>format_final_report: Format report with all data
    format_final_report-->>data_enrichment_agent: Formatted report
    data_enrichment_agent-->>root_agent: Investment research report
    root_agent-->>User: Complete report (Now/1Y/5Y trends)
```
