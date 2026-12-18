"""Developer 1 PR Automation CLI (Odd PRs: 001, 003, ..., 119)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import run_cli

if __name__ == "__main__":
    raise SystemExit(
        run_cli(
            dev_id=1,
            name_env="DEV1_GIT_NAME",
            email_env="DEV1_GIT_EMAIL",
            token_env="DEVELOPER_1_GITHUB_TOKEN",
        )
    )
