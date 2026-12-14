import json
import subprocess
from pathlib import Path


def get_terraform_outputs():
    """Read resource identifiers from Terraform outputs."""
    project_root = Path(__file__).resolve().parents[1]
    terraform_dir = project_root / "terraform"

    result = subprocess.run(
        ["terraform", "output", "-json"],
        cwd=terraform_dir,
        capture_output=True,
        text=True,
        check=True,
    )
    raw = json.loads(result.stdout)
    return {key: value["value"] for key, value in raw.items()}
