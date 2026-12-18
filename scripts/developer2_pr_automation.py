"""Developer 2 PR Automation CLI (Even PRs: 002, 004, ..., 120)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from pr_automation_core import run_cli

if __name__ == "__main__":
    raise SystemExit(
        run_cli(
            dev_id=2,
            name_env="DEV2_GIT_NAME",
            email_env="DEV2_GIT_EMAIL",
            token_env="DEVELOPER_2_GITHUB_TOKEN",
        )
    )
