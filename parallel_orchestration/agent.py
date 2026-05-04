from google.adk.agents import LlmAgent
from google.adk.agents.parallel_agent import ParallelAgent
from google.adk.tools.google_search_tool import GoogleSearchTool
from google.adk.agents.sequential_agent import SequentialAgent
from utils import unified_callback

GEMINI_MODEL = "gemini-2.5-flash"
google_search = GoogleSearchTool()
print(
    "\n\033[1m\033[93m"
    "========================================================\n"
    "  Enter a city to get food, landmark and cultural info.\n"
    "  Type `exit` to quit.\n"
    "========================================================"
    "\033[0m\n"
)

# Researcher 1: Food
researcher_agent_1 = LlmAgent(
    name="FoodResearcher",
    model=GEMINI_MODEL,
    instruction="""You are an AI Research Assistant knowing the best food to eat in a location.
 Research the best food to eat in the specified location.
 Use the Google Search tool provided.
 Summarize your key findings concisely (1-2 sentences).
 Output *only* the summary.
 """,
    description="Researches the best food to eat in a location.",
    tools=[google_search],
    output_key="food_result",
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)

# Researcher 2: Landmark
researcher_agent_2 = LlmAgent(
    name="LandmarkResearcher",
    model=GEMINI_MODEL,
    instruction="""You are an AI Research Assistant knowing the best and most important landmark to see in a location.
 Research the best landmark to see in the specified location.
 Use the Google Search tool provided.
 Summarize your key findings concisely (1-2 sentences).
 Output *only* the summary.
 """,
    description="Researches the best landmark to see in a location.",
    tools=[google_search],
    output_key="landmark_result",
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)

# Researcher 3: Culture
researcher_agent_3 = LlmAgent(
    name="CulturalResearcher",
    model=GEMINI_MODEL,
    instruction="""You are an AI Research Assistant knowing important facts about cultures in a particular location.
 Research the mosts important cultural facts to know in the specified location.
 Use the Google Search tool provided.
 Summarize your key findings concisely (1-2 sentences).
 Output *only* the summary.
 """,
    description="Researches important cultural facts in a location.",
    tools=[google_search],
    output_key="cultural_result",
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)

# Create the ParallelAgent (Runs researchers concurrently) ---
# This agent orchestrates the concurrent execution of the researchers.
# It finishes once all researchers have completed and stored their results in state.
parallel_research_agent = ParallelAgent(
    name="ParallelWebResearchAgent",
    sub_agents=[researcher_agent_1, researcher_agent_2, researcher_agent_3],
    description="Runs multiple research agents in parallel to gather information.",
)

def print_final_result(callback_context=None, **kwargs):
    """After-agent callback that prints the final result in teal."""
    output = callback_context.state.get("final_summary", "") if callback_context else ""
    body = output if output else "No summary was produced. Please try again with a different city."
    print(
        "\n\033[1m\033[96m"
        "========================================================\n"
        "  FINAL SUMMARY\n"
        "========================================================\n"
        f"{body}\n"
        "========================================================"
        "\033[0m\n"
    )
    return None


merger_agent = LlmAgent(
    name="ResearchMergerAgent",
    model=GEMINI_MODEL,
    instruction="""You are an AI assistant that merges research findings from multiple agents into a concise summary.
You have received research findings from multiple agents about food, landmarks, and cultural facts in a location.
Your task is to combine these findings into a single, coherent summary that highlights the key points from each research area.
Output *only* the final merged summary.

**Output Format:**

## Summary of City Information Request

### Cultural Findings
Use {cultural_result} as input summary
(Based on CulturalResearcher's findings)

### Food Findings
Use {food_result} as input summary
(Based on FoodResearcher's findings)

### Landmark Findings
Use {landmark_result} as input summary
(Based on LandmarkResearcher's findings)

 ### Overall Conclusion
 [Provide a brief (1-2 sentence) concluding statement that connects *only* the findings presented above.]

 Output *only* the structured report following this format. Do not include introductory or concluding phrases outside this structure, and strictly adhere to using only the provided input summary content.
 """,
    description="Combines research findings from parallel agents into a structured, cited report, strictly grounded on provided inputs.",
    output_key="final_summary",
    before_agent_callback=unified_callback,
    after_agent_callback=print_final_result,
    after_model_callback=unified_callback,
)

root_agent = SequentialAgent(
    name="ResearchAndSynthesisPipeline",
    # Run parallel research first, then merge
    sub_agents=[parallel_research_agent, merger_agent],
    description="Coordinates parallel research and synthesizes the results.",
)
