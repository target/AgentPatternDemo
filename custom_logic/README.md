# 12. Custom Logic Pattern

## Description

Mixing LLM reasoning with deterministic code for precise calculations. This pattern demonstrates separating external API calls (Google Search) from custom Python logic (inflation calculation) using multiple agents.

### Use Case

Determine inflation adjusted prices for products.

* **Personas:** Financial Analyst, E-commerce Manager, Data Researcher.
* **External Resources:** Google Search API, Custom Python Functions.
* **Workflow: Historical Price Inflation Calculator**
    1. **Root Agent:** Receives user query (e.g., "onion 1970").
    2. **Search Agent:** Uses Google Search to find historical price data.
    3. **Inflation Agent:** Calls custom Python function with price and year.
    4. **Code Execution:**

        ```python
        historic_price = float(price)
        current_year = 2025
        historic_year = int(year)
        # Simple approximation: 3% average inflation per year
        inflated_price = historic_price * (1.03 ** (current_year - historic_year))
        ```

    5. **Root Agent:** Returns the inflation-adjusted price to the user.

## Sample Execution

```bash
(.venv) iw25-aiagent-patterndemo % adk run custom_logic
...
**** Enter a product and year to get inflation adjusted price info, type `exit` to exit ****
Running agent price_information_agent, type exit to exit.
[user]: onion 1970
[AGENT] 'price_information_agent' before_agent: starting...
[AGENT] 'search_agent' before_agent: starting...
[AGENT] 'search_agent' after_model: LLM responded: Price: 12.6, Year: 1970...
[AGENT] 'search_agent' before_agent: starting...
[AGENT] 'inflation_agent' before_agent: starting...
[AGENT] 'inflation_agent' after_model: LLM responded: ...
[TOOL] Event: before_tool, Details: preparing to call tool 'get_inflation_price'
[TOOL] Event: after_tool, Details: tool 'get_inflation_price' returned: {'status': 'success', 'report': 'A product costing $12.6 in 1970 would cost approximately $64.04 tod...
[AGENT] 'inflation_agent' after_model: LLM responded: A product costing $12.6 in 1970 would cost approximately $64.04 today....
[AGENT] 'inflation_agent' before_agent: starting...
[price_information_agent]: A product costing $12.6 in 1970 would cost approximately $64.04 today.
[AGENT] 'price_information_agent' before_agent: starting...
[user]: exit
```

## Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant RootAgent as Root Agent<br/>(price_information_agent)
    participant SearchAgent as Search Agent<br/>(search_agent)
    participant GoogleSearch as Google Search API
    participant InflationAgent as Inflation Agent<br/>(inflation_agent)
    participant CustomFunc as Custom Python Function<br/>(get_inflation_price)

    User->>RootAgent: "onion 1970"
    activate RootAgent
    
    RootAgent->>SearchAgent: Delegate to search_agent
    activate SearchAgent
    SearchAgent->>GoogleSearch: Search for "onion price 1970"
    GoogleSearch-->>SearchAgent: Historical price data
    SearchAgent-->>RootAgent: "Price: 0.50, Year: 1970"
    deactivate SearchAgent
    
    RootAgent->>InflationAgent: Delegate to inflation_agent
    activate InflationAgent
    InflationAgent->>CustomFunc: get_inflation_price("0.50", "1970")
    Note over CustomFunc: Calculate: 0.50 * (1.03^55)
    CustomFunc-->>InflationAgent: {"status": "success", "report": "..."}
    InflationAgent-->>RootAgent: Inflation calculation result
    deactivate InflationAgent
    
    RootAgent-->>User: "A product costing $0.50 in 1970<br/>would cost approximately $2.63 today."
    deactivate RootAgent
```

## Quick Start

From the project root directory (`iw25-aiagent-patterndemo`):

1. **Activate Environment:** `source .venv/bin/activate`
2. **Run Agent:** `adk run custom_logic`
3. **Deactivate (when done):** `deactivate`
