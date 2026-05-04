# 8. Parallel Orchestration

## Description

Multiple agents execute sub-tasks concurrently (fan-out); a final process synthesizes outputs (fan-in). Ideal for reducing latency or gathering diverse perspectives.

## Use Case

The user enters a city, and multiple research gather information and another synthesizes it into a report.

* **Personas:** Food Researcher, Cultural Researcher, Landscape Researcher, Research consoliditor.
* **External Resources:** NA
* **Workflow: City Travel Info**
    1. **root_agent**: Extracts city name from user and delegates to **parallel_research_agent** and then **merger_agent**.
    2. **parallel_research_agent**: orchestrates the concurrent execution of the researchers
        * *researcher_agent_1: Food Research*
        * *researcher_agent_2: Landmark Research*
        * *researcher_agent_3: Culure Research*
    3. **merger_agent**: Combines research results and creates final report.
    4. **merger_agent** returns formatted city info to **root_agent** that returns it to the user.

### Usage Example

```bash
(.venv) user@hostname iw25-aiagent-patterndemo % adk run parallel_orchestration
...
**** Enter a city to get a food, landmark and cultural info about, type `exit` to exit ****
Running agent ResearchAndSynthesisPipeline, type exit to exit.
[user]: phoenix
[AGENT] 'FoodResearcher' before_agent: starting...
[AGENT] 'LandmarkResearcher' before_agent: starting...
[AGENT] 'CulturalResearcher' before_agent: starting...
[AGENT] 'LandmarkResearcher' after_model: LLM responded: Camelback Mountain is widely considered the best landmark to see in Phoenix, known for its majestic ...
[LandmarkResearcher]: Camelback Mountain is widely considered the best landmark to see in Phoenix, known for its majestic dromedary shape, challenging hiking trails, and panoramic views of the surrounding Valley. Other notable landmarks include Papago Park, home to the Desert Botanical Garden and Phoenix Zoo, and the unique Tovrea Castle.
[AGENT] 'LandmarkResearcher' before_agent: starting...
[AGENT] 'CulturalResearcher' after_model: LLM responded: Phoenix, Arizona, is a vibrant cultural melting pot with deep roots in its Hohokam indigenous herita...
[CulturalResearcher]: Phoenix, Arizona, is a vibrant cultural melting pot with deep roots in its Hohokam indigenous heritage, known for developing an extensive ancient irrigation system. The city's culture is significantly shaped by its large Mexican-American population and other diverse communities, evident in its cuisine, festivals like Dia de los Muertos, and Spanish colonial architecture. Phoenix also boasts a thriving arts scene with numerous museums like the Heard Museum focusing on Native American art, public art installations, and a growing culinary landscape that embraces Southwestern ingredients.
[AGENT] 'CulturalResearcher' before_agent: starting...
[AGENT] 'FoodResearcher' after_model: LLM responded: Phoenix offers a diverse culinary scene with must-try dishes such as the iconic Sonoran Hot Dog, a b...
[FoodResearcher]: Phoenix offers a diverse culinary scene with must-try dishes such as the iconic Sonoran Hot Dog, a bacon-wrapped hot dog with various toppings, and the acclaimed Rosa Pizza from Pizzeria Bianco. Other popular foods include Central Texas-style beef brisket from Little Miss BBQ, traditional Native American fry bread, and various Mexican specialties like chimichangas and machaca.
[AGENT] 'FoodResearcher' before_agent: starting...
[AGENT] 'ResearchMergerAgent' before_agent: starting...
[AGENT] 'ResearchMergerAgent' after_model: LLM responded: ## Summary of City Information Request

### Cultural Findings
Phoenix, Arizona, is a vibrant cultura...
[ResearchMergerAgent]: ## Summary of City Information Request

### Cultural Findings
Phoenix, Arizona, is a vibrant cultural melting pot with deep roots in its Hohokam indigenous heritage, known for developing an extensive ancient irrigation system. The city's culture is significantly shaped by its large Mexican-American population and other diverse communities, evident in its cuisine, festivals like Dia de los Muertos, and Spanish colonial architecture. Phoenix also boasts a thriving arts scene with numerous museums like the Heard Museum focusing on Native American art, public art installations, and a growing culinary landscape that embraces Southwestern ingredients.

### Food Findings
Phoenix offers a diverse culinary scene with must-try dishes such as the iconic Sonoran Hot Dog, a bacon-wrapped hot dog with various toppings, and the acclaimed Rosa Pizza from Pizzeria Bianco. Other popular foods include Central Texas-style beef brisket from Little Miss BBQ, traditional Native American fry bread, and various Mexican specialties like chimichangas and machaca.

### Landmark Findings
Camelback Mountain is widely considered the best landmark to see in Phoenix, known for its majestic dromedary shape, challenging hiking trails, and panoramic views of the surrounding Valley. Other notable landmarks include Papago Park, home to the Desert Botanical Garden and Phoenix Zoo, and the unique Tovrea Castle.

### Overall Conclusion
Phoenix offers a rich cultural experience rooted in indigenous and Mexican-American influences, reflected in its diverse culinary scene featuring Sonoran hot dogs and traditional fry bread. Visitors can explore iconic natural landmarks like Camelback Mountain and cultural sites such as the Heard Museum, all contributing to the city's unique identity.
[AGENT] 'ResearchMergerAgent' before_agent: starting...
[user]: exit
```

### Sequence Diagram

```mermaid
sequenceDiagram
    actor User
    participant root_agent as Root Agent
    participant parallel_research_agent as Parallel Research Agent
    participant researcher_1 as Food Researcher
    participant researcher_2 as Landmark Researcher
    participant researcher_3 as Culture Researcher
    participant merger_agent as Merger Agent

    User->>root_agent: Enter city name
    root_agent->>parallel_research_agent: Delegate research
    
    par Concurrent Research
        parallel_research_agent->>researcher_1: Research best food
        researcher_1->>researcher_1: Google Search
        researcher_1-->>parallel_research_agent: food_result
    and
        parallel_research_agent->>researcher_2: Research landmarks
        researcher_2->>researcher_2: Google Search
        researcher_2-->>parallel_research_agent: landmark_result
    and
        parallel_research_agent->>researcher_3: Research culture
        researcher_3->>researcher_3: Google Search
        researcher_3-->>parallel_research_agent: cultural_result
    end
    
    parallel_research_agent-->>root_agent: All results collected
    root_agent->>merger_agent: Merge results
    merger_agent->>merger_agent: Combine food_result, landmark_result, cultural_result
    merger_agent-->>root_agent: Formatted report
    root_agent-->>User: Final city information
```
