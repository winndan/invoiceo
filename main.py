from fastmcp import FastMCP
from pathlib import Path
import json
from datetime import datetime
from typing import List, Dict, Any

# ----------------------------
# MCP INITIALIZATION
# ----------------------------
mcp = FastMCP("Invoice MCP Server")

# ----------------------------
# DIRECTORIES
# ----------------------------
BASE_DIR = Path(__file__).parent.resolve()
TEMPLATE_DIR = BASE_DIR / "templates"
RENDER_DIR = BASE_DIR / "rendered"

TEMPLATE_DIR.mkdir(exist_ok=True)
RENDER_DIR.mkdir(exist_ok=True)

# ----------------------------
# UTILITIES
# ----------------------------
def load_template(template_id: str) -> dict:
    path = TEMPLATE_DIR / f"{template_id}.json"
    if not path.exists():
        raise ValueError("Template not found")
    return json.loads(path.read_text())


def generate_invoice_number() -> str:
    return f"INV-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}"


# ==========================================================
# TEMPLATE REGISTRY (NON-AI, TRUSTED)
# ==========================================================

@mcp.tool
def list_templates() -> List[dict]:
    """
    List available invoice templates.
    """
    templates = []
    for path in TEMPLATE_DIR.glob("*.json"):
        data = json.loads(path.read_text())
        templates.append({
            "template_id": data["template_id"],
            "label": data["label"],
            "industry": data.get("industry", "general")
        })
    return templates


@mcp.tool
def get_template_schema(template_id: str) -> dict:
    """
    Get the full template schema.
    """
    return load_template(template_id)


# ==========================================================
# INVOICE PARSER (AI-ASSISTED)
# ==========================================================

@mcp.tool
def parse_invoice_input(text: str) -> dict:
    """
    Extract structured invoice data from raw user input.
    AI-assisted. NO calculations here.
    """
    return {
        "line_items": [],
        "amount_paid": None,
        "due_date": None,
        "notes": text
    }


# ==========================================================
# TEMPLATE FILLER (SAFE, STRUCTURED)
# ==========================================================

@mcp.tool
def fill_invoice_template(template_id: str, parsed_data: dict) -> dict:
    """
    Fill template fields using parsed invoice data.
    Layout and schema are locked.
    """
    template = load_template(template_id)

    filled = {
        "template_id": template_id,
        "invoice_number": generate_invoice_number(),
        "invoice_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "business": template["business"],
        "client": {},
        "line_items": parsed_data.get("line_items", []),
        "amount_paid": parsed_data.get("amount_paid", 0),
        "due_date": parsed_data.get("due_date"),
        "notes": parsed_data.get("notes"),
    }

    return filled


# ==========================================================
# VALIDATOR (NON-NEGOTIABLE)
# ==========================================================

@mcp.tool
def validate_invoice(filled_invoice: dict) -> dict:
    """
    Validate invoice math and required fields.
    Deterministic. No AI.
    """
    errors = []
    total = 0

    for item in filled_invoice.get("line_items", []):
        qty = item.get("qty", 0)
        rate = item.get("rate", 0)

        if qty < 0 or rate < 0:
            errors.append("Negative quantity or rate detected")

        total += qty * rate

    paid = filled_invoice.get("amount_paid", 0)
    balance = total - paid

    if balance < 0:
        errors.append("Amount paid exceeds total")

    if not filled_invoice.get("invoice_number"):
        errors.append("Missing invoice number")

    if errors:
        return {
            "status": "error",
            "errors": errors
        }

    filled_invoice["subtotal"] = total
    filled_invoice["balance"] = balance

    return {
        "status": "ok",
        "invoice": filled_invoice
    }


# ==========================================================
# RENDERER (NON-AI)
# ==========================================================

@mcp.tool
def render_invoice(template_id: str, validated_invoice: dict) -> str:
    """
    Render final invoice output (JSON for MVP).
    """
    output_path = RENDER_DIR / f"{validated_invoice['invoice_number']}.json"
    output_path.write_text(json.dumps(validated_invoice, indent=2))
    return str(output_path)


@mcp.tool
def get_rendered_invoice(path: str) -> bytes:
    """
    Download rendered invoice.
    """
    return Path(path).read_bytes()


# ==========================================================
# SERVER ENTRYPOINT
# ==========================================================

if __name__ == "__main__":
    mcp.run(transport="http", port=8000)
