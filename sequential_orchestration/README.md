# 7. Sequential Orchestration

## Description

Agents chained in a linear pipeline where output of one is input for the next. Ideal for structured, repeatable processes.

## Workflow

* **Personas:** City Info Agent, Timezone service, Weather API, Formatting service
* **External Resources:** Google Search API, Custom Python Functions.
* **Workflow: Gather City Info**
    1. **root_agent**: Extracts city name from user and delegates to **city_info_agent**.
    2. **city_info_agent**: Orchestrates **Sequence of operations** to get info about the city.
       1. From LLM get Landmark and timezone info.
       2. **get_weather(city)** Gets weather info from API (currently stubbed).
       3. **get_current_time(tz_identifier)** Using info from LLM (timezone) get current info from system.
       4. **format_city_info(city, weather, landmark, time)** Apply custom format to all in the information gathered.
    3. **city_info_agent** returns formatted city info to **root_agent** that returns it to the user.

### Usage Example

```bash
(.venv) user@hostname iw25-aiagent-patterndemo % adk run sequential_orchestration
Log setup complete: /var/folders/j_/_063vsjx3gg8b0168fzx63040000gn/T/agents_log/agent.20251211_162452.log
To access latest log: tail -F /var/folders/j_/_063vsjx3gg8b0168fzx63040000gn/T/agents_log/agent.latest.log
/Users/userid/Documents/GitHub/iw25-aiagent-patterndemo/.venv/lib/python3.13/site-packages/google/adk/cli/cli.py:174: UserWarning: [EXPERIMENTAL] InMemoryCredentialService: This feature is experimental and may change or be removed in future versions without notice. It may introduce breaking changes at any time.
  credential_service = InMemoryCredentialService()
/Users/userid/Documents/GitHub/iw25-aiagent-patterndemo/.venv/lib/python3.13/site-packages/google/adk/auth/credential_service/in_memory_credential_service.py:33: UserWarning: [EXPERIMENTAL] BaseCredentialService: This feature is experimental and may change or be removed in future versions without notice. It may introduce breaking changes at any time.
  super().__init__()
**** Enter a city to get a landmark and current time, type `exit` to exit ****
Running agent city_information_agent, type exit to exit.
[user]: phoenix, az
[AGENT] 'city_information_agent' before_agent: starting...
[AGENT] 'city_info_agent' before_agent: starting...
[AGENT] 'city_info_agent' after_model: LLM responded: ...
[TOOL] Event: before_tool, Details: preparing to call tool 'get_weather'
[PYTHON] Calling function: get_weather
[TOOL] Event: after_tool, Details: tool 'get_weather' returned: {'status': 'success', 'report': 'The weather in phoenix, az is pleasant.'}...
[AGENT] 'city_info_agent' after_model: LLM responded: ...
[TOOL] Event: before_tool, Details: preparing to call tool 'get_current_time'
[PYTHON] Calling function: get_current_time
[TOOL] Event: after_tool, Details: tool 'get_current_time' returned: {'status': 'success', 'report': '2025-12-11 16:25:02 MST-0700'}...
[AGENT] 'city_info_agent' after_model: LLM responded: ...
[TOOL] Event: before_tool, Details: preparing to call tool 'format_city_info'
[PYTHON] Calling function: format_city_info
[TOOL] Event: after_tool, Details: tool 'format_city_info' returned: LANDMARK: Camelback Mountain TIME: N/A WEATHER: N/A

Enjoy your trip to phoenix, az!...
[AGENT] 'city_info_agent' after_model: LLM responded: {"format_city_info_response": {"result": "LANDMARK: Camelback Mountain TIME: N/A WEATHER: N/A\n\nEnj...
[AGENT] 'city_info_agent' before_agent: starting...
[city_information_agent]: Phoenix, AZ is home to Camelback Mountain. Enjoy your trip to phoenix, az!
[AGENT] 'city_information_agent' before_agent: starting...
[user]: 
```

### Sequence Diagram

```mermaid
sequenceDiagram
    participant User
    participant root_agent
    participant city_info_agent
    participant LLM as LLM Knowledge
    participant get_weather
    participant get_current_time
    participant format_city_info

    User->>root_agent: Enter city name
    root_agent->>city_info_agent: Delegate city request
    
    Note over city_info_agent: Sequential Orchestration
    
    city_info_agent->>LLM: Determine landmark
    LLM-->>city_info_agent: Landmark name
    
    city_info_agent->>LLM: Determine timezone
    LLM-->>city_info_agent: Timezone identifier
    
    city_info_agent->>get_weather: get_weather(city)
    get_weather-->>city_info_agent: Weather data (stubbed)
    
    city_info_agent->>get_current_time: get_current_time(tz_identifier)
    get_current_time-->>city_info_agent: Current time
    
    city_info_agent->>format_city_info: format_city_info(city, weather, landmark, time)
    format_city_info-->>city_info_agent: Formatted output
    
    city_info_agent-->>root_agent: Return formatted city info
    root_agent-->>User: Display result
```

## Quick Start

From the project root directory (`iw25-aiagent-patterndemo`):

1. **Activate Environment:** `source .venv/bin/activate`
2. **Run Agent:** `adk run sequential_orchestration`
3. **Deactivate (when done):** `deactivate`
