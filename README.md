# AI Agent Design Patterns

This repository documents a few essential design patterns for building autonomous, reliable, and scalable AI agents.

## Setup

You'll need to install pyenv and the Google ADK, and get a Gemini API key.

### Install Pyenv

[Instructions to install pyenv](https://github.com/pyenv/pyenv#installation).

<details markdown="1"><summary>Don't forget the part of the instructions that initializes pyenv.</summary>

```shell
eval "$(pyenv init -)"
eval "$(pyenv virtualenv-init -)"
```

</details>

### Get a Gemini API Key

[Instructions](https://ai.google.dev/gemini-api/docs/api-key)

Each demo folder requires a `.env` file containing your API key.
Create one in every demo directory you plan to run (e.g. `react/.env`, `parallel_orchestration/.env`) that contains:

```bash
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=your-api-key-here
```

### Install Google ADK

Get Google ADK installed on your machine, from <https://google.github.io/adk-docs/>

## Quick Start

From the project root directory (`iw25-aiagent-patterndemo`):

1. **Create & Activate Environment** `python3 -m venv .venv && source .venv/bin/activate`
2. **Install dependencies** `pip install -r requirements.txt`
3. **Configure API key** Create a `.env` file inside the demo folder you want to run (e.g. `parallel_orchestration/.env`) with the following contents:

```bash
GOOGLE_GENAI_USE_VERTEXAI=FALSE
GOOGLE_API_KEY=<your-api-key>
```

4. **Run Agent** `adk run <demo_name>` (ex. `adk run parallel_orchestration`)
5. **Deactivate (when done)** `deactivate`

## Which Agent To Use

Choosing the right agent pattern depends on your specific requirements. Use this decision guide to find the best fit:

### Quick Decision Tree

```mermaid
graph TD
    Start[Is it a single straightforward task?]
    Start -->|Yes| Simple[ReAct or Tool Use]
    Start -->|No| Quality[Does it need quality improvement?]
    Quality -->|Yes| Improve[Reflection or Iterative Refinement]
    Quality -->|No| Independent[Multiple independent tasks?]
    Independent -->|Yes| Parallel[Parallel Orchestration]
    Independent -->|No| Linear[Linear workflow?]
    Linear -->|Yes| Sequential[Sequential Orchestration]
    Linear -->|No| Complex[Planning or Hierarchical Orchestration]
    
    style Simple fill:#90EE90
    style Improve fill:#87CEEB
    style Parallel fill:#FFD700
    style Sequential fill:#FFD700
    style Complex fill:#FF6347
```

### **Need a single agent to complete a task**

* **Basic task with tools?** → [Tool Use Pattern](#2-tool-use-pattern)
* **Need reasoning steps visible?** → [ReAct Pattern](#1-react-reasoning-and-acting)
* **Need to remember context across sessions?** → [Memory-Augmented Pattern](#3-memory-augmented-pattern-rag)
* **Complex goal that needs breaking down?** → [Planning Pattern](#planning-pattern-task-decomposition)

### **I Need to improve output quality**

* **Want agent to self-critique?** → [Reflection and Critique Pattern](#5-reflection-and-critique-pattern)
* **Need multiple refinement passes?** → [Iterative Refinement Pattern](#6-iterative-refinement-pattern)

### **Need multiple agents working together**

* **Linear workflow (A → B → C)?** → [Sequential Orchestration](#7-sequential-orchestration)
* **Independent tasks (do them all at once)?** → [Parallel Orchestration](#8-parallel-orchestration)
* **One boss delegating to specialists?** → [Hierarchical Orchestration](#9-hierarchical-orchestration-managercoordinator)
* **Agents collaborating freely?** → [Swarm Orchestration](#10-swarmcollaborative-orchestration)

### **Need control and safety**

* **Require human approval for actions?** → [Human-in-the-Loop Pattern](#11-human-in-the-loop-hitl-pattern)
* **Mix AI with deterministic logic?** → [Custom Logic Pattern](#12-custom-logic-pattern)

## Design Patterns

These patterns are categorized into four main groups:

* **Foundational Behaviors**
* **Adaptation**
* **Orchestration**
* **Governance**

### Group 1: Foundational Behaviors

These patterns define the core mechanisms that enable a single agent to perceive its environment, reason about tasks, maintain context, and act autonomously.

#### 1. ReAct (Reasoning and Acting)

**Description:** The fundamental operating loop for most modern agents. It interleaves *Thought* (reasoning about the task), *Action* (using a tool or responding), and *Observation* (input from the environment) to drive goal-directed behavior. This implementation demonstrates an iterative document refinement workflow with a write-critique-refine loop.

##### ReAct Demos

[ReAct](./react/)

#### 2. Tool Use Pattern

**Description:** The ability of an agent to autonomously determine when and how to use external tools to overcome the inherent limitations of the LLM (e.g., knowledge cutoffs, inability to perform math).

##### Tool Use Demos

Many of the existing examples implement tools usage, so there is not a specific example for this pattern:

[Sequential Orchestration](./sequential_orchestration/)
[Parallel Orchestration](./parallel_orchestration/)
[Custom Logic](./custom_logic/)

#### 3. Memory-Augmented Pattern (RAG)

**Description:** Integrating external memory mechanisms (like vector databases) to allow the agent to store and retrieve information beyond the context window, enabling long-term persistence.

##### Memory-Augmented Demo

To Do

#### Planning Pattern (Task Decomposition)

**Description:** Breaking down a high-level investment thesis into research subtasks, assigning them to specialized agents, and dynamically adapting the quantitative criteria based on the initial screening results.

##### Planning Demo

[Planning](./planning/)

---

### Group 2: Adaptation and Improvement

Patterns focused on enhancing quality and reliability through feedback loops.

#### 5. Reflection and Critique Pattern

**Description:** An agent (or separate "critic") evaluates the output against goals or metrics to provide feedback for correction.

##### Reflection and Critique Pattern

[ReAct](./react/)

#### 6. Iterative Refinement Pattern

**Description:** Progressively enhancing an output stored in a shared state until a termination condition is met (e.g., passing tests).

##### Iterative Refinement Demo

To Do

---

### Group 3: Orchestration and Collaboration

Patterns for multi-agent coordination.

#### 7. Sequential Orchestration

**Description** Agents chained in a linear pipeline where output of one is input for the next. Ideal for structured, repeatable processes.

##### Sequential Orchestration Demo

[Sequential Orchestration](./sequential_orchestration/)

#### 8. Parallel Orchestration

**Description:** Multiple agents execute sub-tasks concurrently (fan-out); a final process synthesizes outputs (fan-in). Ideal for reducing latency or gathering diverse perspectives.

##### Parallel Orchestration Demo

[Parallel Orchestration](./parallel_orchestration/)

#### 9. Hierarchical Orchestration (Manager/Coordinator)

**Description:** A central "manager" agent decomposes goals and delegates to specialized "worker" agents.

##### Hierarchal Demo

To Do

#### 10. Swarm/Collaborative Orchestration

**Description:** A decentralized approach where agents communicate "all-to-all" to achieve emergent solutions.

##### Swarm Demo

To Do

---

### Group 4: Governance and Control

Pragmatic patterns for safety, risk, and business logic integration.

#### 11. Human-in-the-Loop (HITL) Pattern

**Description:** Integrating human approval at critical steps, especially for high-stakes or low-confidence actions.

##### Human-in-the-loop Demo

To Do

#### 12. Custom Logic Pattern

**Description:** Mixing LLM reasoning with deterministic code for precise calculations. This pattern demonstrates separating external API calls (Google Search) from custom Python logic (inflation calculation) using multiple agents.

##### Custom Logic Demo

[Custom Logic](./custom_logic/)
