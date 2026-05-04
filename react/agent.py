# This example was taken from ADK samples and copied without changes
# Reference --> https://google.github.io/adk-docs/get-started/quickstart/ to learn the setup

from google.adk.agents import LoopAgent, LlmAgent, SequentialAgent
from google.adk.tools.tool_context import ToolContext
from utils import unified_callback

print(
    "\n\033[1m\033[93m"
    "========================================================\n"
    "  Enter a topic to generate and refine a short story.\n"
    "  Type `exit` to quit.\n"
    "========================================================"
    "\033[0m\n"
)

# --- Constants ---
APP_NAME = "doc_writing_app_v3"  # New App Name
USER_ID = "dev_user_01"
SESSION_ID_BASE = "loop_exit_tool_session"  # New Base Session ID
GEMINI_MODEL = "gemini-2.5-flash"
STATE_INITIAL_TOPIC = "initial_topic"

# --- State Keys ---
STATE_CURRENT_DOC = "current_document"
STATE_CRITICISM = "criticism"
# Define the exact phrase the Critic should use to signal completion
COMPLETION_PHRASE = "No major issues found."


# --- Tool Definition ---
def exit_loop(tool_context: ToolContext):
    """Call this function ONLY when the critique indicates no further changes are needed, signaling the iterative process should end."""
    print(f"  [Tool Call] exit_loop triggered by {tool_context.agent_name}")
    tool_context.actions.escalate = True
    # Return empty dict as tools should typically return JSON-serializable output
    return {}


# --- Agent Definitions ---

# STEP 1: Initial Writer Agent (Runs ONCE at the beginning)
initial_writer_agent = LlmAgent(
    name="InitialWriterAgent",
    model=GEMINI_MODEL,
    include_contents="default",
    instruction="""You are a Creative Writing Assistant tasked with starting a story.
    Write the *first draft* of a short story (aim for 2-4 sentences).
    Base the content *only* on the topic provided by the user in their message. Try to introduce a specific element (like a character, a setting detail, or a starting action) to make it engaging.

    Output *only* the story/document text. Do not add introductions or explanations.
""",
    description="Writes the initial document draft based on the topic, aiming for some initial substance.",
    output_key=STATE_CURRENT_DOC,
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    after_model_callback=unified_callback,
)

# STEP 2a: Critic Agent (Inside the Refinement Loop)
critic_agent_in_loop = LlmAgent(
    name="CriticAgent",
    model=GEMINI_MODEL,
    include_contents="none",
    instruction=f"""You are a Constructive Critic AI reviewing a short document draft (typically 2-6 sentences). Your goal is balanced feedback.

    **Document to Review:**
    ```
    {{current_document}}
    ```

    **Task:**
    Review the document for clarity, engagement, and basic coherence according to the initial topic (if known).

    IF you identify 1-2 *clear and actionable* ways the document could be improved to better capture the topic or enhance reader engagement (e.g., "Needs a stronger opening sentence", "Clarify the character's goal"):
    Provide these specific suggestions concisely. Output *only* the critique text.

    ELSE IF the document is coherent, addresses the topic adequately for its length, and has no glaring errors or obvious omissions:
    Respond *exactly* with the phrase "{COMPLETION_PHRASE}" and nothing else. It doesn't need to be perfect, just functionally complete for this stage. Avoid suggesting purely subjective stylistic preferences if the core is sound.

    Do not add explanations. Output only the critique OR the exact completion phrase.
""",
    description="Reviews the current draft, providing critique if clear improvements are needed, otherwise signals completion.",
    output_key=STATE_CRITICISM,
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    after_model_callback=unified_callback,
)


# STEP 2b: Refiner/Exiter Agent (Inside the Refinement Loop)
refiner_agent_in_loop = LlmAgent(
    name="RefinerAgent",
    model=GEMINI_MODEL,
    # Relies solely on state via placeholders
    include_contents="none",
    instruction=f"""You are a Creative Writing Assistant refining a document based on feedback OR exiting the process.
    **Current Document:**
    ```
    {{current_document}}
    ```
    **Critique/Suggestions:**
    {{criticism}}

    **Task:**
    Analyze the 'Critique/Suggestions'.
    IF the critique is *exactly* "{COMPLETION_PHRASE}":
    You MUST call the 'exit_loop' function. Do not output any text.
    ELSE (the critique contains actionable feedback):
    Carefully apply the suggestions to improve the 'Current Document'. Output *only* the refined document text.

    Do not add explanations. Either output the refined document OR call the exit_loop function.
""",
    description="Refines the document based on critique or exits the loop if no issues are found.",
    tools=[exit_loop],
    output_key=STATE_CURRENT_DOC,
    before_agent_callback=unified_callback,
    after_agent_callback=unified_callback,
    before_tool_callback=unified_callback,
    after_tool_callback=unified_callback,
    after_model_callback=unified_callback,
)

# STEP 2: The Loop (Refinement Cycle)
# This agent orchestrates the iterative refinement process
refinement_loop = LoopAgent(
    name="RefinementLoop",
    # Agent order is crucial: Critique first, then Refine/Exit
    sub_agents=[
        critic_agent_in_loop,
        refiner_agent_in_loop,
    ],
    max_iterations=5,  # Limit loops
)

def print_final_result(*args, **kwargs):
    """After-agent callback that reprints the final document in teal."""
    callback_context = next(
        (arg for arg in args if "CallbackContext" in str(type(arg))), None
    ) or kwargs.get("callback_context")
    doc = callback_context.state.get(STATE_CURRENT_DOC, "") if callback_context else ""
    body = doc if doc else "No story was produced. Please try again with a different topic."
    print(
        "\n\033[1m\033[96m"
        "========================================================\n"
        "  FINAL STORY\n"
        "========================================================\n"
        f"{body}\n"
        "========================================================"
        "\033[0m\n"
    )
    return None


# STEP 3: Final Presenter Agent
final_presenter_agent = LlmAgent(
    name="FinalPresenterAgent",
    model=GEMINI_MODEL,
    include_contents="none",
    instruction="""You are presenting the final version of a refined document to the user.

    **Final Document:**
    ```
    {current_document}
    ```

    Output *only* the following, with no additional commentary:
    ---
    FINAL STORY:
    {current_document}
    ---
    """,
    description="Presents the final refined document to the user.",
    before_agent_callback=unified_callback,
    after_agent_callback=print_final_result,
    after_model_callback=unified_callback,
)

# STEP 4: Overall Sequential Pipeline
root_agent = SequentialAgent(
    name="IterativeWritingPipeline",
    sub_agents=[
        initial_writer_agent,  # Run first to create initial doc
        refinement_loop,       # Then run the critique/refine loop
        final_presenter_agent, # Present the finished result
    ],
    description="Writes an initial document and then iteratively refines it with critique using an exit tool.",
)
