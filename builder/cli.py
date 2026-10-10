import importlib
import sys
from pathlib import Path

# Locate the sources directory relative to cli.py
SOURCES_DIR = Path(__file__).resolve().parent / "sources"


def get_available_domains() -> list[str]:
    """Scans sources directory and returns available domain names (e.g., ['array30', 'moe'])."""
    if not SOURCES_DIR.exists():
        return []
    return [
        f.stem for f in SOURCES_DIR.glob("*.py")
        if f.name != "__init__.py" and not f.name.startswith("_")
    ]


def dispatch_command(domain: str, action: str):
    """Dynamically imports the domain module and runs the requested action function."""
    available = get_available_domains()

    if domain not in available:
        print(f"❌ Unknown domain '{domain}'. Available: {', '.join(available)}")
        sys.exit(1)

    try:
        # Dynamic import: equivalent to `from .sources import array30`
        module = importlib.import_module(f".sources.{domain}", package=__package__)
    except Exception as e:
        print(f"❌ Failed to load domain module '{domain}': {e}")
        sys.exit(1)

    # Check if the requested action (e.g., 'update', 'pull', 'clear') exists in that module
    action_func = getattr(module, action, None)
    if not callable(action_func):
        print(f"❌ Domain '{domain}' does not support action '{action}'")
        sys.exit(1)

    # Execute the action
    print(f"⚙️ Running {domain}:{action}...")
    action_func()


def main():
    # Example arguments: python cli.py array30 update
    if len(sys.argv) < 3:
        print(f"Usage: python -m builder <domain> <action>")
        print(f"Available domains: {get_available_domains()}")
        sys.exit(1)

    target_domain = sys.argv[1]
    target_action = sys.argv[2]
    dispatch_command(target_domain, target_action)

if __name__ == "__main__":
    main()