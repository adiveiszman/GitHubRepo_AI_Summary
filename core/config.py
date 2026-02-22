import os

# GitHub Configuration
GITHUB_API_BASE = "https://api.github.com"
RAW_GITHUB_BASE = "https://raw.githubusercontent.com"
DEFAULT_BRANCHES = ["main", "master"]

# File Filtering
BINARY_EXTENSIONS = {
    '.png', '.jpg', '.jpeg', '.gif', '.ico', '.pdf', '.zip', '.tar', '.gz', 
    '.exe', '.dll', '.so', '.dylib', '.bin', '.pyc', '.woff', '.woff2', '.ttf', '.eot'
}

LOCK_FILES = {
    'package-lock.json', 'yarn.lock', 'pnpm-lock.yaml', 'poetry.lock', 
    'composer.lock', 'Gemfile.lock', 'go.sum', 'Cargo.lock'
}

CONFIG_FILES = {
    'README.md', 'package.json', 'pom.xml', 'pyproject.toml', 
    'requirements.txt', 'setup.py', 'go.mod', 'Cargo.toml'
}

# LLM Configuration
NEBIUS_BASE_URL = "https://api.tokenfactory.nebius.com/v1/"
DEFAULT_MODEL = "meta-llama/Llama-3.3-70B-Instruct"
LLM_TIMEOUT = 30.0
DEFAULT_TEMPERATURE = 0.3
DEFAULT_MAX_TOKENS = 1500
MAX_FILE_CHARS = 2000

# Prompts
SYSTEM_PROMPT = (
    "You are an expert software architect. Analyze the provided repository structure and contents. "
    "Return a JSON object with the following fields:\n"
    "- 'summary': A concise overview of the project's purpose. This field MUST be a string.\n"
    "- 'technologies': A list of the main programming languages, frameworks, and tools used. This field MUST be a string[].\n"
    "- 'structure': A description of the core directory layout and architecture. This field MUST be a string.\n"
    "Return ONLY valid JSON."
)
