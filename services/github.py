import httpx
import os
from typing import Dict, Any, List, Tuple
from core.config import (
    GITHUB_API_BASE, 
    RAW_GITHUB_BASE, 
    BINARY_EXTENSIONS, 
    LOCK_FILES, 
    CONFIG_FILES,
    DEFAULT_BRANCHES,
    MAX_FILE_CHARS
)

def _parse_github_url(github_url: str) -> Tuple[str, str]:
    """Extracts owner and repository name from a GitHub URL."""
    path_parts = [p for p in github_url.rstrip("/").split("/") if p]
    try:
        if "github.com" in path_parts:
            idx = path_parts.index("github.com")
            owner, repo = path_parts[idx+1], path_parts[idx+2].removesuffix(".git")
        else:
            owner, repo = path_parts[-2], path_parts[-1].removesuffix(".git")
        return owner, repo
    except (IndexError, ValueError):
        raise ValueError("Invalid GitHub URL format. Use 'github.com/owner/repo'")

async def _fetch_repo_tree(client: httpx.AsyncClient, owner: str, repo: str) -> Tuple[List[Dict[str, Any]], str]:
    """Fetches the recursive file tree from GitHub."""
    try:
        repo_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}"
        repo_resp = await client.get(repo_url)
        
        if repo_resp.status_code == 404:
             raise ValueError(f"GitHub repository '{owner}/{repo}' not found or is private.")
        elif repo_resp.status_code == 403:
             raise ValueError(f"Access to '{owner}/{repo}' is forbidden.")
        
        repo_resp.raise_for_status()

        for branch in DEFAULT_BRANCHES:
            tree_url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/git/trees/{branch}?recursive=1"
            response = await client.get(tree_url)
            if response.status_code == 200:
                tree_data = response.json().get("tree", [])
                if not tree_data:
                    raise ValueError(f"The repository '{owner}/{repo}' appears to be empty.")
                return tree_data, branch
        
        raise Exception(f"Could not find a valid branch (tried {DEFAULT_BRANCHES}).")

    except (httpx.ConnectError, httpx.TimeoutException) as e:
        raise Exception(f"Network error reaching GitHub: {str(e)}")
    except httpx.HTTPStatusError as e:
        raise Exception(f"GitHub API Error: {e.response.status_code}")

def _filter_tree(raw_tree: List[Dict[str, Any]]) -> Tuple[List[str], List[str]]:
    """Filters tree and identifies key files."""
    filtered_paths = []
    files_to_fetch = []

    for item in raw_tree:
        path = item["path"]
        name = path.split("/")[-1]
        if any(part in [".git", "node_modules"] for part in path.split("/")) or name in LOCK_FILES:
            continue
        if os.path.splitext(path.lower())[1] in BINARY_EXTENSIONS:
            continue
        filtered_paths.append(path)
        if item["type"] == "blob" and "/" not in path:
            if path.upper() == "README.MD" or path in CONFIG_FILES:
                files_to_fetch.append(path)
    return filtered_paths, files_to_fetch

async def _fetch_file_contents(client: httpx.AsyncClient, owner: str, repo: str, branch: str, files: List[str]) -> Dict[str, str]:
    """Downloads content of selected files."""
    contents = {}
    for path in files:
        url = f"{RAW_GITHUB_BASE}/{owner}/{repo}/{branch}/{path}"
        try:
            resp = await client.get(url)
            if resp.status_code == 200:
                contents[path] = resp.text[:MAX_FILE_CHARS]
        except Exception:
            pass
    return contents

async def get_repo_context(github_url: str) -> Dict[str, Any]:
    """Coordinator method for GitHub data extraction."""
    owner, repo = _parse_github_url(github_url)
    headers = {"Accept": "application/vnd.github.v3+json", "User-Agent": "Repo-Summarizer"}
    if token := os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = f"token {token}"

    async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
        raw_tree, branch = await _fetch_repo_tree(client, owner, repo)
        tree_paths, files_to_fetch = _filter_tree(raw_tree)
        file_contents = await _fetch_file_contents(client, owner, repo, branch, files_to_fetch)

        return {
            "tree": "\n".join(tree_paths),
            "file_contents": file_contents
        }
