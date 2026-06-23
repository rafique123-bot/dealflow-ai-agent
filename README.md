# 🚀 DealFlow AI
### Autonomous B2B Lead Research & Outreach Agent

> *An AI agent that researches target companies and drafts personalized cold outreach emails — in under 30 seconds.*

[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-red.svg)](https://streamlit.io)
[![Anthropic](https://img.shields.io/badge/Claude-claude--sonnet--4--6-orange.svg)](https://anthropic.com)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 📋 What It Does

DealFlow AI is an autonomous B2B sales intelligence agent built on the Anthropic Claude API. Given a target company name and your product pitch, it:

1. **Researches** the company using real-time web search (news, products, funding, team size)
2. **Analyzes** pain points and identifies the most relevant buyer persona
3. **Drafts** a highly personalized cold outreach email — subject line, hook, value prop, and CTA

The entire process takes **under 30 seconds** and produces output that rivals 20+ minutes of manual SDR research.

---

## 🏗️ Architecture

```
User Input (Company Name + Your Product)
        │
        ▼
┌─────────────────────────────┐
│      Claude claude-sonnet-4-6       │
│   (Tool-Use Agentic Loop)   │
│                             │
│  1. Plan searches           │
│  2. Execute web_search      │◄──── Web Search Tool
│  3. Read & reason           │
│  4. Search again if needed  │
│  5. Draft email             │
└─────────────────────────────┘
        │
        ▼
┌─────────────────────────────┐
│     Streamlit UI            │
│  ┌────────┐  ┌───────────┐  │
│  │Research│  │Email Draft│  │
│  │Summary │  │  Output   │  │
│  └────────┘  └───────────┘  │
└─────────────────────────────┘
```

**Agent Loop Pattern:**
```python
while True:
    response = claude.messages.create(model=..., tools=[web_search], messages=history)
    if response.stop_reason != "tool_use":
        break  # Agent is done — extract final output
    # Execute tool calls and add results back to history
    for block in response.content:
        if block.type == "tool_use":
            result = execute_search(block.input["query"])
            history.append(tool_result(block.id, result))
```

---

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.11 or higher
- An Anthropic API key ([get one here](https://console.anthropic.com))
- Git

### 1. Clone the Repository

```bash
(https://github.com/rafique123-bot/dealflow-ai-agent)
cd dealflow-ai-agent
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# macOS / Linux
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Your API Key

Create a `.env` file in the project root:

```bash
echo "ANTHROPIC_API_KEY=your_api_key_here" > .env
```

Or set it as an environment variable:

```bash
# macOS / Linux
export ANTHROPIC_API_KEY=your_api_key_here

# Windows (PowerShell)
$env:ANTHROPIC_API_KEY="your_api_key_here"
```

### 5. Run the App

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

---

## 📁 Project Structure

```
dealflow-ai/
├── app.py                  # Streamlit UI entry point
├── agent/
│   ├── __init__.py
│   ├── loop.py             # Core agentic loop implementation
│   ├── prompts.py          # System prompt & output format definitions
│   └── parser.py           # Email output parsing & formatting
├── requirements.txt
├── .env.example            # Template for API key setup
├── .gitignore
└── README.md
```

---

## 💻 Core Files Explained

### `agent/loop.py` — The Agentic Loop

The heart of DealFlow AI. Implements the observe-act-reflect-repeat pattern:

```python
def run_agent(company_name: str, your_product: str) -> dict:
    """
    Runs the DealFlow AI agentic loop.
    Returns a dict with keys: research_summary, email_subject, email_body
    """
    client = anthropic.Anthropic()
    
    messages = [
        {"role": "user", "content": f"Research {company_name}. We sell: {your_product}"}
    ]
    
    web_search_tool = {
        "type": "web_search_20250305",
        "name": "web_search"
    }
    
    while True:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=[web_search_tool],
            messages=messages
        )
        
        if response.stop_reason != "tool_use":
            return parse_output(response.content)
        
        # Process tool calls
        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        
        for block in response.content:
            if block.type == "tool_use":
                # web_search returns results automatically via Anthropic API
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": "Search executed"
                })
        
        messages.append({"role": "user", "content": tool_results})
```

### `agent/prompts.py` — System Prompt

The system prompt defines the agent's role, research depth requirements, and output format. Key design decisions:
- Role-frames the agent as a "senior B2B sales intelligence analyst"
- Requires minimum 3 searches before drafting
- Specifies exact XML-delimited output sections for reliable parsing

---

## 📦 Requirements

```txt
anthropic>=0.30.0
streamlit>=1.35.0
python-dotenv>=1.0.0
```

---

## 🎯 Example Output

**Input:** Company: `Notion` | Product: `AI-powered sales analytics platform`

**Email Draft Generated:**

> **Subject:** Notion's ops team scales fast — analytics usually don't
>
> Hi [Name],
>
> Saw Notion just expanded the enterprise tier — congrats on the growth. At that velocity, keeping sales visibility sharp across a bigger team tends to get messy fast.
>
> [Product] gives ops-heavy teams like yours a single pane for pipeline health, rep performance, and forecast accuracy — without the 3-day BI queue. Teams at similar growth stages typically see forecast accuracy improve within the first quarter.
>
> Worth a 20-min call to see if it's a fit? Happy to work around your calendar.

---

## 🧠 Course Concepts Applied

This project applies the following concepts from the **5-Day AI Agents Intensive with Google**:

| Concept | Implementation |
|---------|---------------|
| Tool Use & Function Calling | `web_search_20250305` tool via Claude API |
| Agentic Loop | `while` loop with tool-use detection |
| Multi-Step Reasoning | Sequential: research → analyze → draft |
| Prompt Engineering | Role framing, depth constraints, structured output |
| Structured Output | XML-delimited sections parsed by `parser.py` |
| Real-World Agent Design | Genuine SDR workflow automation |

---

## 🚀 Deployment (Streamlit Cloud)

1. Push your code to a public GitHub repository
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Connect your GitHub account and select the repo
4. Add `ANTHROPIC_API_KEY` in the Secrets section
5. Click Deploy — your app will be live at `https://your-app.streamlit.app`

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙋 Questions?

Built as a capstone project for the **5-Day AI Agents Intensive Vibe Coding Course with Google**.

Feel free to open an issue or reach out via the submission thread.
