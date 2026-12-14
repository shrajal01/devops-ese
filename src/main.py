import argparse
from pathlib import Path
import yaml

from aws_resources import get_terraform_outputs
from drift_detector import detect_drift
from remediation import remediate_failed_checks
from report_generator import generate_reports


def main():
    parser = argparse.ArgumentParser(description="AWS configuration drift detector")
    parser.add_argument(
        "--remediate", action="store_true",
        help="Apply supported fixes to failed compliance checks"
    )
    args = parser.parse_args()

    project_root = Path(__file__).resolve().parents[1]
    config_path = project_root / "config" / "rules.yaml"
    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    outputs = get_terraform_outputs()
    print("\\n[1/3] Checking current AWS configuration...")
    before = detect_drift(config, outputs)

    for item in before:
        print(f"{item['status']:4} | {item['check']} | actual={item['actual']}")

    actions = []
    if args.remediate:
        print("\\n[2/3] Remediating failed checks...")
        actions = remediate_failed_checks(before, config, outputs)
        for action in actions:
            print(f"{action['status']:7} | {action['check']} | {action['action']}")
            if action.get("error"):
                print(f"         Error: {action['error']}")
        print("\\n[3/3] Verifying AWS configuration again...")
        after = detect_drift(config, outputs)
    else:
        print("\\nRemediation not requested. Re-run with --remediate to apply fixes.")
        after = before

    for item in after:
        print(f"{item['status']:4} | {item['check']} | actual={item['actual']}")

    json_path, html_path = generate_reports(before, after, actions)
    print(f"\\nReports saved:\\n- {json_path}\\n- {html_path}")


if __name__ == "__main__":
    main()
