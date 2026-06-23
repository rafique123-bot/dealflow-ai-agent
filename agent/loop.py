import os
import re
import anthropic
from agent.prompts import SYSTEM_PROMPT


def run_agent(company_name: str, your_product: str) -> dict:
    """
    Runs the DealFlow AI agentic loop.
    Returns a dict with keys: research_summary, email_subject, email_body
    """
    try:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            return {"error": "ANTHROPIC_API_KEY not set. Please add it to your .env file or Streamlit secrets."}

        client = anthropic.Anthropic(api_key=api_key)

        messages = [
            {
                "role": "user",
                "content": (
                    f"Research the company '{company_name}' and draft a personalized cold outreach email.\n"
                    f"The product/service we are selling: {your_product}\n\n"
                    f"Start by searching for information about {company_name} — "
                    f"their products, recent news, company size, and any relevant announcements. "
                    f"Run at least 3 searches before drafting."
                )
            }
        ]

        web_search_tool = {
            "type": "web_search_20250305",
            "name": "web_search"
        }

        max_iterations = 10
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            response = client.messages.create(
                model="claude-sonnet-4-6",
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=[web_search_tool],
                messages=messages
            )

            if response.stop_reason != "tool_use":
                final_text = ""
                for block in response.content:
                    if hasattr(block, "text"):
                        final_text += block.text
                return parse_output(final_text)

            messages.append({"role": "assistant", "content": response.content})

            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": "Search completed successfully."
                    })

            if tool_results:
                messages.append({"role": "user", "content": tool_results})

        return {"error": "Agent reached maximum iterations without completing. Please try again."}

    except anthropic.AuthenticationError:
        return {"error": "Invalid API key. Please check your ANTHROPIC_API_KEY."}
    except anthropic.RateLimitError:
        return {"error": "Rate limit hit. Please wait a moment and try again."}
    except Exception as e:
        return {"error": str(e)}


def parse_output(text: str) -> dict:
    """Parse the XML-tagged output from the agent."""

    def extract(tag: str) -> str:
        pattern = rf"<{tag}>(.*?)</{tag}>"
        match = re.search(pattern, text, re.DOTALL)
        return match.group(1).strip() if match else ""

    research_summary = extract("RESEARCH_SUMMARY")
    email_subject = extract("EMAIL_SUBJECT")
    email_body = extract("EMAIL_BODY")

    if not research_summary and not email_subject:
        return {
            "research_summary": "Research complete — see email for details.",
            "email_subject": "Following up",
            "email_body": text.strip()
        }

    research_html = ""
    for line in research_summary.split("\n"):
        line = line.strip().lstrip("-•").strip()
        if line:
            research_html += f"• {line}<br>"

    return {
        "research_summary": research_html,
        "email_subject": email_subject,
        "email_body": email_body
    }
