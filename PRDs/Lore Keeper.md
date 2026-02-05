# Project "LoreKeeper" - Product Requirements Document

## 1\. Executive Summary

- **One-Sentence Pitch:** A RAG-constrained story writing assistant that uses local AI agents to generate scene variations that strictly adhere to established story canon and "constraints."
- **The "Why":** Standard LLMs hallucinate inconsistencies or lose the plot. This tool solves that by forcing the AI to write against a "limited knowledge database" (the story bible), acting as a collaborative editor rather than just a generator.
- **Target Tech Stack:**
- **Frontend:** Vue.js (Responsive Web).
- **Backend:** Python (FastAPI/Flask recommended for agent orchestration).
- **AI Layer:** Local AI via OpenAI/Ollama API protocols.
- **Database:** Vector DB (for RAG) + SQLite/PostgreSQL (for App State).

## 2\. User Stories & Personas

- **Primary User:** The "Architect" Writer (Solo developer/writer who wants granular control over story consistency).
- **User Story 1 (Setup):** "As a writer, I want to upload my 'Story Bible' (canon facts/tone) so that the AI knows the rules of my world before it writes a word."
- **User Story 2 (Generation):** "As a writer, I want to input a scene prompt and get 3 distinct variations so I can choose the best direction."
- **User Story 3 (Feedback Loop):** "As a writer, I want to 'Accept' a variation into the Canon, which immediately updates the RAG database so future generations remember this event."
- **User Story 4 (Correction):** "As a writer, I want to 'Deny' a variation with a note, so the system learns what *not* to do next time."

## 3\. Functional Requirements (The "What")

| Feature ID | Feature Name | Description | Priority |
| --- | --- | --- | --- |
| **FR-01** | **RAG Ingestion** | System parses text files (Canon) into a vector store. | **MVP** |
| **FR-02** | **Agent Router** | A "Manager" agent that takes user input and instructs "Writer" agents. | **MVP** |
| **FR-03** | **Writer Agents** | AI workers that generate text *only* using the RAG constraints + user prompt. | **MVP** |
| **FR-04** | **Canon Commitment** | "Add to Canon" button adds the generated text back into the RAG immediately. | **MVP** |
| **FR-05** | **Feedback Loop** | "Deny with Reason" updates a "Negative Constraints" store. | **MVP** |
| **FR-06** | **Character Agents** | Distinct agents with *their own* private RAGs (personality/history) to simulate reactions. | **Future** |
| **FR-07** | **Cloud AI Switcher** | Toggle between Local (Ollama) and Cloud (Claude/GPT-4). | **Future** |

## 4\. Technical Architecture

- **Frontend (Vue.js):**
    
- Single View (MVP): Split screen. Left side = Chat/Controls. Right side = Generated Variations cards.
    
- State Management: Pinia (for handling complex story state).
    
- **Backend (Python):**
    
- API Framework: FastAPI (high performance, easy async for AI calls).
    
- **Orchestration Engine:** Custom Python logic (or LangGraph/CrewAI if preferred) to handle the `Router -> Writer` flow.
    
- **RAG:** LlamaIndex or LangChain handling local vector storage (e.g., ChromaDB).
    
- **Data Flow:**
    

1.  User Input -> Router Agent.
2.  Router -> Queries Vector DB (Canon).
3.  Router -> Prompts Writer Agent with (Input + Canon Context).
4.  Writer -> Returns Variation.
5.  User Action -> Updates Vector DB.

## 5\. The "MVP" Roadmap (Phase 1)

- **Scope:** Web interface only. Single Shared RAG (Story Bible). No specific "Character" agents yet (Writers handle dialogue generally).
    
- **Strictly Out of Scope:**
    
- Native Linux Desktop App (GUI).
    
- Cloud API integrations (strictly Local/Ollama for now).
    
- Character-specific RAGs (Simulations).
    
- Mobile-specific layouts (just standard responsive scaling).
    
- **Success Metric:** "I can load a story summary, ask for a scene, get a response that references a specific detail from the summary, and save it back to the memory."
    

## 6\. Iteration & Future Features (Phase 2+)

- **Phase 2: The Simulation Layer (Character AI):**
    
- Introduce "Character Agents" that run *before* the Writer Agent.
    
- *Workflow:* Writer proposes event -> Character Agent (check RAG) -> Reacts -> Writer adjusts scene.
    
- **Phase 3: The Native Experience (Linux):**
    
- Port Frontend to a Desktop wrapper (e.g., Tauri or Electron) or rewrite UI in Python (PyQt/Textual) if performance demands it.
    
- Goal: Dedicated Text Editor with a "Copilot" sidebar.
    
- **Phase 4: Cloud Expansion:**
    
- Add API keys for ChatGPT/Claude/Gemini to handle heavy lifting or long-context reasoning.
    

## 7\. Design & UX Guidelines

- **Vibe:** "Editor's Desk." Clean, focus-oriented, dark mode default (for long writing sessions).
    
- **Layout:**
    
- **Input Area:** Bottom or Top centered.
    
- **Canvas:** Central reading area.
    
- **Agent Log:** (Visible toggled sidebar) See what the Router is thinking/retrieving (crucial for debugging RAG).
    
- **Design System:** Keep it lightweight. TailwindCSS with a typography plugin.
    

## 8\. Testing & Validation Strategy

- **RAG Accuracy Test:**

1.  Input a fact into the "Story Bible" (e.g., "The hero has a scar on his left cheek").
2.  Prompt the AI to describe the hero.
3.  *Pass:* AI mentions the scar. *Fail:* AI omits it or puts it on the right cheek.

- **Canon Update Test:**

1.  Generate a scene.
2.  Click "Add to Canon."
3.  Ask a question about that new scene in the next turn.
4.  Verify retrieval.

* * *

## 9\. AI Prompting Instructions (Special Section)

> **Note for the AI:**  
> This project relies heavily on **context management**.
> 
> 1.  **Project Structure:** When scaffolding, ensure the Backend (Python/RAG logic) is decoupled from the Frontend (Vue). We will eventually move the backend logic into a local desktop app, so keep the API cleanly separated.
> 2.  **The "Router":** In the MVP, the Router is simple. It just formats the prompt with RAG data. Do not over-engineer this into a complex autonomous agent yet.
> 3.  **Local First:** Assume all API calls go to `localhost:11434` (Ollama default). Do not hardcode OpenAI endpoints unless they are swappable configuration variables.

* * *

### **Suggested Next Step**

Since you are the solo dev, I recommend we start by generating the **folder structure** and the **Backend RAG logic** (the core Python engine) before touching Vue.js.

**Would you like me to generate the file structure and the `requirements.txt` for the Python backend to get the RAG engine running?**