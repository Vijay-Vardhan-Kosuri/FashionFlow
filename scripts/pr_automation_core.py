"""Shared Git + GitHub REST API PR automation engine for FashionFlow."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from pr_roadmap import PR_ROADMAP, PRSpec


REPO_ROOT = Path(__file__).resolve().parent.parent


def run_git(args: list[str], env: dict[str, str] | None = None, check: bool = True, secret: str = "") -> str:
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    proc = subprocess.run(
        ["git", *args],
        cwd=str(REPO_ROOT),
        env=merged_env,
        capture_output=True,
        text=True,
    )
    out = (proc.stdout or "").strip()
    err = (proc.stderr or "").strip()
    if secret:
        out = out.replace(secret, "***")
        err = err.replace(secret, "***")
    if check and proc.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed ({proc.returncode}): {err or out}")
    return out


def parse_github_repo() -> tuple[str, str]:
    remote = run_git(["remote", "get-url", "origin"])
    match = re.search(r"github\.com[:/](?P<owner>[^/]+)/(?P<repo>[^/.]+)(?:\.git)?$", remote)
    if not match:
        raise RuntimeError(f"Could not parse GitHub owner/repo from origin URL: {remote}")
    return match.group("owner"), match.group("repo")


def github_api(
    method: str,
    path: str,
    token: str,
    payload: dict | None = None,
) -> tuple[int, dict | list | None]:
    url = f"https://api.github.com{path}"
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    headers = {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "FashionFlow-PR-Automation",
    }
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            raw = resp.read().decode("utf-8")
            return resp.status, json.loads(raw) if raw else None
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8") if exc.fp else ""
        try:
            parsed = json.loads(raw) if raw else {"message": str(exc)}
        except json.JSONDecodeError:
            parsed = {"message": raw or str(exc)}
        return exc.code, parsed


def ensure_clean_base(base_branch: str, push_url: str | None, secret: str) -> None:
    run_git(["checkout", base_branch])
    if push_url:
        run_git(["pull", "--ff-only", push_url, base_branch], check=False, secret=secret)


def process_pr(
    pr: PRSpec,
    *,
    dev_id: int,
    git_name: str,
    git_email: str,
    token: str,
    owner: str,
    repo: str,
    base_branch: str,
    push: bool,
    merge: bool,
    allow_empty: bool,
    no_wait: bool,
    dry_run: bool,
) -> None:
    tag = f"[Dev {dev_id} | PR {pr.number:03d}]"
    print(f"{tag} {pr.title} ({pr.branch})")

    if dry_run:
        print(f"  DRY-RUN: commit '{pr.commit_message}', push={push}, merge={merge}")
        return

    push_url = f"https://x-access-token:{token}@github.com/{owner}/{repo}.git" if token else None
    ensure_clean_base(base_branch, push_url if push else None, token)

    # Create/reset feature branch from base_branch
    run_git(["checkout", "-B", pr.branch, base_branch])

    author_env = {
        "GIT_AUTHOR_NAME": git_name,
        "GIT_AUTHOR_EMAIL": git_email,
        "GIT_COMMITTER_NAME": git_name,
        "GIT_COMMITTER_EMAIL": git_email,
    }
    commit_args = ["commit", "-m", pr.commit_message]
    if allow_empty:
        commit_args.append("--allow-empty")
    run_git(commit_args, env=author_env)

    if push:
        if not token:
            raise RuntimeError("GitHub PAT token is required for --push.")
        run_git(["push", "-u", push_url, pr.branch, "--force-with-lease"], secret=token)
        print(f"  Pushed {pr.branch}")

    if merge:
        if not token:
            raise RuntimeError("GitHub PAT token is required for --merge.")
        pr_body = (
            f"### {pr.phase}\n\n"
            f"- **PR #:** {pr.number:03d}\n"
            f"- **Branch:** `{pr.branch}`\n"
            f"- **Author:** {git_name} (`{git_email}`)\n"
            f"- **Commit:** `{pr.commit_message}`\n"
        )
        status_code, resp = github_api(
            "POST",
            f"/repos/{owner}/{repo}/pulls",
            token,
            {
                "title": pr.title,
                "head": pr.branch,
                "base": base_branch,
                "body": pr_body,
            },
        )
        pr_num = None
        if status_code in (200, 201) and isinstance(resp, dict):
            pr_num = resp.get("number")
            print(f"  Opened GitHub PR #{pr_num}")
        elif status_code == 422:
            # Find existing open PR for this branch
            _, existing = github_api(
                "GET",
                f"/repos/{owner}/{repo}/pulls?state=open&head={owner}:{pr.branch}",
                token,
            )
            if isinstance(existing, list) and existing:
                pr_num = existing[0].get("number")
                print(f"  Using existing GitHub PR #{pr_num}")
            else:
                raise RuntimeError(f"Failed to open PR {pr.number:03d}: {resp}")
        else:
            raise RuntimeError(f"GitHub PR creation failed ({status_code}): {resp}")

        if not no_wait:
            time.sleep(2)

        merge_code, merge_resp = github_api(
            "PUT",
            f"/repos/{owner}/{repo}/pulls/{pr_num}/merge",
            token,
            {
                "commit_title": f"{pr.commit_message} (#{pr_num})",
                "merge_method": "squash",
            },
        )
        if merge_code not in (200, 201):
            raise RuntimeError(f"Failed to merge PR #{pr_num} ({merge_code}): {merge_resp}")
        print(f"  Merged PR #{pr_num} into {base_branch}")

        # Clean up remote feature branch
        github_api("DELETE", f"/repos/{owner}/{repo}/git/refs/heads/{pr.branch}", token)

    # Return cleanly to base branch
    run_git(["checkout", base_branch])
    if push and merge and push_url:
        run_git(["pull", "--ff-only", push_url, base_branch], check=False, secret=token)
        run_git(["branch", "-D", pr.branch], check=False)


def run_cli(
    *,
    dev_id: int,
    name_env: str,
    email_env: str,
    token_env: str,
) -> int:
    parser = argparse.ArgumentParser(description=f"FashionFlow Developer {dev_id} PR Automation")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help=f"List PRs assigned to Developer {dev_id}")

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--push", action="store_true", help="Push branch to origin")
    common.add_argument("--merge", action="store_true", help="Open and merge GitHub PR")
    common.add_argument("--allow-empty", action="store_true", help="Allow empty git commits")
    common.add_argument("--no-wait", action="store_true", help="Skip wait delay before merging")
    common.add_argument("--dry-run", action="store_true", help="Preview without modifying git or GitHub")
    common.add_argument("--base-branch", default="main", help="Target base branch (default: main)")
    common.add_argument("--all-prs", action="store_true", help="Include all 120 PRs instead of only this developer's 60 PRs")

    p_one = sub.add_parser("run-pr", parents=[common], help="Run a single PR by number")
    p_one.add_argument("number", type=int, help="PR number (1-120)")

    p_all = sub.add_parser("run-all", parents=[common], help=f"Run all PRs for Developer {dev_id}")
    p_all.add_argument("--start", type=int, default=1, help="Start PR number (inclusive)")
    p_all.add_argument("--end", type=int, default=120, help="End PR number (inclusive)")

    args = parser.parse_args()

    assigned = PR_ROADMAP if getattr(args, "all_prs", False) else [p for p in PR_ROADMAP if p.developer == dev_id]

    if args.command == "list":
        for p in assigned:
            print(f"PR {p.number:03d} | {p.branch} | {p.title}")
        print(f"Total assigned to Developer {dev_id}: {len(assigned)} PRs")
        return 0

    git_name = os.environ.get(name_env) or run_git(["config", "user.name"], check=False) or f"Developer {dev_id}"
    git_email = os.environ.get(email_env) or run_git(["config", "user.email"], check=False) or f"dev{dev_id}@fashionflow.local"
    token = os.environ.get(token_env) or os.environ.get("GITHUB_TOKEN", "")

    if (args.push or args.merge) and not args.dry_run and not token:
        print(f"ERROR: Set {token_env} (or GITHUB_TOKEN) before using --push or --merge.", file=sys.stderr)
        return 1

    owner, repo = parse_github_repo()

    if args.command == "run-pr":
        targets = [p for p in PR_ROADMAP if p.number == args.number]
        if not targets:
            print(f"ERROR: PR {args.number} not found in roadmap.", file=sys.stderr)
            return 1
    else:
        targets = [p for p in assigned if args.start <= p.number <= args.end]

    print(f"FashionFlow Developer {dev_id} Automation -> {owner}/{repo} ({len(targets)} PRs)")
    try:
        for pr in targets:
            process_pr(
                pr,
                dev_id=dev_id,
                git_name=git_name,
                git_email=git_email,
                token=token,
                owner=owner,
                repo=repo,
                base_branch=args.base_branch,
                push=args.push,
                merge=args.merge,
                allow_empty=args.allow_empty,
                no_wait=args.no_wait,
                dry_run=args.dry_run,
            )
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        run_git(["checkout", args.base_branch], check=False)
        return 1

    print(f"Completed {len(targets)} PR(s) for Developer {dev_id}.")
    return 0
