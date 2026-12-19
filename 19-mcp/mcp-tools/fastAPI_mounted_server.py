"""
mcp_cyber_tools_server.py

FastAPI-mounted FastMCP server exposing five cybersecurity tools over Streamable HTTP:
1. CIS RAG (calls an existing RAG API on port 8000)
2. NVD CVE Lookup
3. CISA KEV Lookup
4. MITRE ATT&CK Lookup
5. EPSS Lookup

Requirements:
    pip install fastmcp fastapi uvicorn requests

Run separately in a terminal:
    python mcp_cyber_tools_server.py

Endpoints:
    - MCP Streamable HTTP: http://127.0.0.1:8001/mcp
    - Health Check REST:   http://127.0.0.1:8001/health
"""

import os
import requests
import uvicorn
from fastapi import FastAPI
from fastmcp import FastMCP

# ---------------------------------------------------------------------
# Initialize FastMCP Server
# ---------------------------------------------------------------------

mcp = FastMCP("Cyber Security MCP Server")

# ---------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------

RAG_API_URL = "http://localhost:8000/ask"

KEY_PATH = r"E:\Lenovo Ideapad 330\company-material\digital-workforce-transformation\ai-upskill-9\key-vault\nvd-database\api.key"
if os.path.exists(KEY_PATH):
    with open(KEY_PATH, "r", encoding="utf-8") as f:
        NVD_API_KEY = f.read().strip()
else:
    NVD_API_KEY = os.environ.get("NVD_API_KEY", "")


# ---------------------------------------------------------------------
# Tool 1 : CIS RAG
# ---------------------------------------------------------------------

@mcp.tool
def query_rag(question: str) -> str:
    """
    Query the CIS Policy Intelligence RAG system.
    Use this tool to retrieve answers from CIS policy documents.
    Input should be a natural language question.
    """
    try:
        response = requests.post(
            RAG_API_URL,
            json={"query": question},
            timeout=60,
        )
        response.raise_for_status()
        result = response.json()
        return result["answer"]
    except requests.exceptions.RequestException as e:
        return f"RAG API error: {str(e)}"


# ---------------------------------------------------------------------
# Tool 2 : NVD CVE Lookup
# ---------------------------------------------------------------------

@mcp.tool
def lookup_cve(keyword: str) -> str:
    """Search NVD for CVEs matching a keyword."""
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0"

    headers = {}
    if NVD_API_KEY:
        headers["apiKey"] = NVD_API_KEY

    try:
        r = requests.get(
            url,
            params={"keywordSearch": keyword, "resultsPerPage": 5},
            headers=headers,
            timeout=30,
        )
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        return f"NVD API error: {str(e)}"

    vulns = r.json().get("vulnerabilities", [])
    if not vulns:
        return "No CVEs found."

    output = []
    for item in vulns:
        cve = item["cve"]
        output.append(
            f"CVE: {cve['id']}\n"
            f"Description:\n{cve['descriptions'][0]['value']}\n"
        )

    return "\n".join(output)


# ---------------------------------------------------------------------
# Tool 3 : CISA KEV
# ---------------------------------------------------------------------

@mcp.tool
def lookup_cisa_kev(keyword: str) -> str:
    """Search CISA Known Exploited Vulnerabilities."""
    url = (
        "https://www.cisa.gov/sites/default/files/"
        "feeds/known_exploited_vulnerabilities.json"
    )

    try:
        r = requests.get(url, timeout=30)
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        return f"CISA KEV API error: {str(e)}"

    data = r.json()
    results = []

    for item in data.get("vulnerabilities", []):
        searchable = (
            item.get("vendorProject", "")
            + item.get("product", "")
            + item.get("shortDescription", "")
        ).lower()

        if keyword.lower() in searchable:
            results.append(
                f"CVE: {item['cveID']}\n"
                f"Vendor: {item['vendorProject']}\n"
                f"Product: {item['product']}\n"
                f"Description:\n{item['shortDescription']}\n"
                f"Required Action:\n{item['requiredAction']}\n"
            )

    return "\n".join(results) if results else "No KEV entries found."


# ---------------------------------------------------------------------
# Tool 4 : MITRE ATT&CK
# ---------------------------------------------------------------------

@mcp.tool
def lookup_attack(keyword: str) -> str:
    """Search MITRE ATT&CK techniques."""
    url = (
        "https://raw.githubusercontent.com/mitre/cti/master/"
        "enterprise-attack/enterprise-attack.json"
    )

    try:
        r = requests.get(url, timeout=60)
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        return f"MITRE ATT&CK fetch error: {str(e)}"

    data = r.json()
    results = []

    for obj in data.get("objects", []):
        if obj.get("type") != "attack-pattern":
            continue

        if keyword.lower() in obj.get("name", "").lower():
            results.append(
                f"Technique:\n{obj['name']}\n"
                f"Description:\n{obj.get('description', '')[:500]}\n"
            )

    return "\n".join(results[:5]) if results else "No ATT&CK technique found."


# ---------------------------------------------------------------------
# Tool 5 : EPSS
# ---------------------------------------------------------------------

@mcp.tool
def lookup_epss(cve: str) -> str:
    """Retrieve the EPSS score for a CVE."""
    url = f"https://api.first.org/data/v1/epss?cve={cve}"

    try:
        r = requests.get(url, timeout=20)
        r.raise_for_status()
    except requests.exceptions.RequestException as e:
        return f"EPSS API error: {str(e)}"

    data = r.json()
    if not data.get("data"):
        return "No EPSS score available."

    result = data["data"][0]
    return (
        f"CVE:\n{result['cve']}\n\n"
        f"EPSS Score:\n{result['epss']}\n\n"
        f"Percentile:\n{result['percentile']}\n"
    )


# ---------------------------------------------------------------------
# FastAPI Mounting & ASGI Lifespan Setup
# ---------------------------------------------------------------------

# Build the Streamable HTTP ASGI sub-application at /mcp
mcp_app = mcp.http_app(path="/mcp")

# Pass mcp_app.lifespan to FastAPI so MCP session managers initialize & shut down cleanly
app = FastAPI(
    title="Cyber Security MCP Server",
    description="FastMCP cybersecurity tools mounted inside FastAPI",
    version="1.0.0",
    lifespan=mcp_app.lifespan,
)


@app.get("/health")
def health_check():
    """Standard REST health check endpoint."""
    return {
        "status": "ok",
        "mcp_endpoint": "http://127.0.0.1:8001/mcp",
        "tools": [
            "query_rag",
            "lookup_cve",
            "lookup_cisa_kev",
            "lookup_attack",
            "lookup_epss",
        ],
    }


# Mount the MCP ASGI app at root (exposes /mcp)
app.mount("/", mcp_app)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8001)