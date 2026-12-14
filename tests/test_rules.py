import unittest
import yaml
from pathlib import Path


class TestComplianceRules(unittest.TestCase):

    def test_all_rules_exist(self):
        project_root = Path(__file__).resolve().parents[1]
        rules_path = project_root / "config" / "rules.yaml"

        with rules_path.open("r", encoding="utf-8") as file:
            config = yaml.safe_load(file)

        checks = config["checks"]

        expected_checks = [
            "vpc_dns_support",
            "security_group_ssh_not_public",
            "s3_public_access_block",
            "s3_versioning",
            "s3_default_encryption"
        ]

        for check in expected_checks:
            self.assertIn(check, checks)


if __name__ == "__main__":
    unittest.main()