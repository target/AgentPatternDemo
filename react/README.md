# 1. ReAct (Reasoning and Acting)

## Description

The fundamental operating loop for most modern agents. It interleaves *Thought* (reasoning about the task), *Action* (using a tool or responding), and *Observation* (input from the environment) to drive goal-directed behavior. This implementation demonstrates an iterative document refinement workflow with a write-critique-refine loop.

* **Personas:** End-User (Story Topic Provider), Agent Developer.
* **External Resources:** None (uses LLM reasoning and exit_loop tool).
* **Workflow: Iterative Document Writing**
    1. **InitialWriterAgent (Action):** Writes first draft (2-4 sentences) based on user's topic.
    2. **Observation:** Draft stored in `current_document` state.
    3. **CriticAgent (Thought):** Reviews document for clarity, engagement, coherence.
    4. **CriticAgent (Action):** Outputs specific critique OR completion phrase "No major issues found."
    5. **Observation:** Critique stored in `criticism` state.
    6. **RefinerAgent (Thought):** Analyzes critique to determine if improvements needed.
    7. **RefinerAgent (Action):** Either refines document based on feedback OR calls `exit_loop` tool if critique signals completion.
    8. **Observation:** Loop continues (max 5 iterations) until `exit_loop` is triggered or iteration limit reached.

### Usage Example

```bash
(.venv) user@hostname iw25-aiagent-patterndemo % adk run react                 
Log setup complete: /var/folders/j_/_063vsjx3gg8b0168fzx63040000gn/T/agents_log/agent.20251211_160911.log
To access latest log: tail -F /var/folders/j_/_063vsjx3gg8b0168fzx63040000gn/T/agents_log/agent.latest.log
/Users/userid/Documents/GitHub/iw25-aiagent-patterndemo/.venv/lib/python3.13/site-packages/google/adk/cli/cli.py:174: UserWarning: [EXPERIMENTAL] InMemoryCredentialService: This feature is experimental and may change or be removed in future versions without notice. It may introduce breaking changes at any time.
  credential_service = InMemoryCredentialService()
/Users/userid/Documents/GitHub/iw25-aiagent-patterndemo/.venv/lib/python3.13/site-packages/google/adk/auth/credential_service/in_memory_credential_service.py:33: UserWarning: [EXPERIMENTAL] BaseCredentialService: This feature is experimental and may change or be removed in future versions without notice. It may introduce breaking changes at any time.
  super().__init__()
Running agent IterativeWritingPipeline, type exit to exit.
[user]: travel in london
[AGENT] 'InitialWriterAgent' before_agent: starting...
[AGENT] 'InitialWriterAgent' after_model: LLM responded: A double-decker bus rumbled past, its scarlet flash momentarily eclipsing the grand facade of Buckin...
[InitialWriterAgent]: A double-decker bus rumbled past, its scarlet flash momentarily eclipsing the grand facade of Buckingham Palace. Sarah, clutching her worn travel guide, smiled, ready to lose herself in the city's ancient stories and modern pulse. She hailed a black cab, pointing towards the faint promise of the Tower Bridge in the distance.
[AGENT] 'InitialWriterAgent' before_agent: starting...
[AGENT] 'CriticAgent' before_agent: starting...
[AGENT] 'CriticAgent' after_model: LLM responded: No major issues found....
[CriticAgent]: No major issues found.
[AGENT] 'CriticAgent' before_agent: starting...
[AGENT] 'RefinerAgent' before_agent: starting...
[AGENT] 'RefinerAgent' after_model: LLM responded: ...
[TOOL] Event: before_tool, Details: preparing to call tool 'exit_loop'
  [Tool Call] exit_loop triggered by RefinerAgent
[TOOL] Event: after_tool, Details: tool 'exit_loop' returned: {}...
[AGENT] 'RefinerAgent' after_model: LLM responded: ...
[AGENT] 'RefinerAgent' before_agent: starting...
[user]: 
```

## Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant root_agent as Root Agent<br/>(Sequential)
    participant initial_writer as Initial Writer
    participant refinement_loop as Refinement Loop<br/>(LoopAgent)
    participant critic as Critic Agent
    participant refiner as Refiner Agent
    participant exit_tool as exit_loop Tool

    User->>root_agent: Enter story topic
    root_agent->>initial_writer: Start writing
    initial_writer->>initial_writer: Generate first draft (2-4 sentences)
    initial_writer-->>root_agent: Store in current_document state
    
    root_agent->>refinement_loop: Begin refinement (max 5 iterations)
    
    loop Until completion or max iterations
        refinement_loop->>critic: Review current_document
        critic->>critic: Analyze for clarity, engagement, coherence
        
        alt Improvements needed
            critic-->>refinement_loop: Store actionable critique in criticism state
            refinement_loop->>refiner: Apply feedback
            refiner->>refiner: Refine document based on critique
            refiner-->>refinement_loop: Update current_document state
        else Document is complete
            critic-->>refinement_loop: Store "No major issues found." in criticism state
            refinement_loop->>refiner: Evaluate critique
            refiner->>exit_tool: Call exit_loop()
            exit_tool-->>refiner: Set escalate flag
            refiner-->>refinement_loop: Exit signal
            refinement_loop-->>root_agent: Break loop
        end
    end
    
    root_agent-->>User: Return final document
```

## Quick Start

From the project root directory (`iw25-aiagent-patterndemo`):

1. **Activate Environment:** `source .venv/bin/activate`
2. **Run Agent:** `adk run react`
3. **Deactivate (when done):** `deactivate`
