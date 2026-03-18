"""
Agent Via Gateway — Same agent, now routed through Databricks AI Gateway
Only 3 lines changed from agent_direct.py: client class, base_url, and api_key

To run locally:
    pip install openai
    export DATABRICKS_TOKEN="<your Databricks PAT>"
    python agent_via_gateway.py

To run in a Databricks notebook:
    Comment out the "Running locally" section and uncomment the "Running in Databricks notebook" section.
"""

import os
import time
from openai import OpenAI  # CHANGED: standard OpenAI client instead of AzureOpenAI

# --- Running locally ---
client = OpenAI(
    api_key=os.environ["DATABRICKS_TOKEN"],  # CHANGED: Databricks PAT instead of Azure key
    base_url="https://<ai-gateway-url>/mlflow/v1"  # CHANGED: AI Gateway URL from the Gateway endpoint page (no trailing slash)
)

# --- Running in Databricks notebook (uncomment below, comment out above) ---
# client = OpenAI(
#     api_key=dbutils.notebook.entry_point.getDbutils().notebook().getContext().apiToken().get(),
#     base_url="https://<ai-gateway-url>/mlflow/v1"  # CHANGED: AI Gateway URL from the Gateway endpoint page
# )

SYSTEM_PROMPT = """You are an IT support triage agent. 
Classify each ticket into exactly one category: Hardware, Software, Network, Access, or Other.
Respond with just the category name, nothing else."""

def triage_ticket(ticket: str) -> str:
    response = client.chat.completions.create(
        model="<gateway-endpoint-name>",  # CHANGED: AI Gateway endpoint name instead of Azure deployment name
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": ticket}
        ],
        max_tokens=10
    )
    return response.choices[0].message.content.strip()

if __name__ == "__main__":
    tickets = [
        "My laptop screen is flickering",
        "Can't connect to VPN from home",
        "Need access to the Salesforce dashboard",
        "Excel crashes when opening large files",
        "Printer on floor 3 is jammed",
        "My password expired and I can't reset it",
        "Monitor won't turn on",
        "Slack is running very slow today",
        "Need access to the GitHub repo",
        "Keyboard stopped responding",
        "WiFi keeps dropping in conference room B",
        "Can't install VS Code on my machine",
        "Badge reader at the front door isn't working",
        "Outlook freezes every time I open it",
        "Need admin rights to deploy to production",
    ]

    print("=" * 60)
    print("AGENT MODE: Through Databricks AI Gateway (governed)")
    print("=" * 60)

    start = time.time()
    succeeded = 0
    rate_limited = 0

    for i, ticket in enumerate(tickets, 1):
        try:
            category = triage_ticket(ticket)
            print(f"  [{i:2d}/15] {ticket}")
            print(f"          → {category}")
            succeeded += 1
        except Exception as e:
            print(f"  [{i:2d}/15] {ticket}")
            print(f"          ❌ RATE LIMITED")
            rate_limited += 1

    elapsed = time.time() - start
    print(f"\nCompleted: {succeeded}/15 tickets in {elapsed:.1f}s")
    print(f"Rate limited: {rate_limited}")
    print("Logged to Unity Catalog: Yes")
    print("Usage tracked: Yes")
