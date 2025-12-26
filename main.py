from fastmcp import FastMCP
from pathlib import Path
import base64

mcp = FastMCP("Image Browser Server")

# Get the directory relative to this script
BASE_DIR = Path(__file__).parent.resolve()
IMAGE_DIR = BASE_DIR / "testingImage"
IMAGE_DIR.mkdir(exist_ok=True) # Creates it if it doesn't exist

@mcp.resource("dir://testingImage")
def list_images() -> str:
    """Returns a list of all files found in the testingImage directory."""
    # Filter for common image extensions
    extensions = {'.png', '.jpg', '.jpeg', '.gif', '.webp'}
    files = [f.name for f in IMAGE_DIR.iterdir() if f.is_file() and f.suffix.lower() in extensions]
    
    if not files:
        return "The testingImage directory is empty."
    
    return "Available images:\n" + "\n".join(files)

@mcp.tool
def get_image_analysis(filename: str) -> str:
    """Read an image from testingImage and return base64 for the agent."""
    image_path = (IMAGE_DIR / filename).resolve()

    if not image_path.is_file() or IMAGE_DIR not in image_path.parents:
        raise ValueError(f"File {filename} not found in testingImage.")

    encoded = base64.b64encode(image_path.read_bytes()).decode("utf-8")
    return f"data:image/png;base64,{encoded}"

if __name__ == "__main__":
    # Standard PydanticAI compatible transport
    mcp.run(transport="http", port=8000)
