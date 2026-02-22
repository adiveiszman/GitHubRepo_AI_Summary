# GitHub Repository Summarizer API

An intelligent API that provides concise summaries, technology stack identification, and structural analysis of any public GitHub repository using Nebius AI.

## Setup and Run Instructions

Assuming a clean machine with Python 3.10+ installed:

### 1. Prepare Environment
Open your terminal and navigate to the project directory

### 2. Create and Activate Virtual Environment
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows use: venv\Scripts\activate
   ```

### 3. Install Dependencies
   ```bash
   pip install -r requirements.txt
   ```

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your Nebius API Key:
   ```text
   NEBIUS_API_KEY=your_key_here
   ```

5. **Start the server:**
   ```bash
   python main.py
   ```


### 6. Test endpoint
```bash
curl -X POST "http://localhost:8000/summarize" \
     -H "Content-Type: application/json" \
     -d '{"github_url": "https://github.com/psf/requests"}'
```

---

## LLM Choice
This project uses `meta-llama/Llama-3.3-70B-Instruct` via the Nebius Token Factory.

**Why?** This model offers a superb balance between high-level reasoning and cost-efficiency. Its ability to understand complex code structures and follow strict JSON formatting instructions makes it ideal for extracting architectural insights from diverse repositories.

---

## Repository Content Handling

To provide the most accurate summary while staying efficient, the API processes repository data as follows:

### What is included:
*   **Recursive File Tree**: A full map of the repository structure (filtered).
*   **README.md**: Usually contains the project’s main purpose and usage instructions.
*   **Top-level Config Files**: Files like `package.json`, `pyproject.toml`, `requirements.txt`, `pom.xml`, etc., which reveal the project's dependencies and build system.
*   **Truncation**: Each file is truncated to the first **2000 characters** to extract the most relevant high-level metadata without overwhelming the LLM's context window.

### What is skipped:
*   **Binary Files**: Images, PDFs, and executables are ignored as they don't provide textual context.
*   **System/Hidden Folders**: The `.git` directory is skipped.
*   **Large Metadata/Dependencies**: `node_modules` and vendor directories are ignored to avoid noise.
*   **Lock Files**: Files like `package-lock.json` or `poetry.lock` are skipped as they are too verbose; we prioritize the main manifest files instead.

### Rationale:
Automated summaries are most effective when they focus on the "blueprint" of the project. By prioritizing configuration files and the README while stripping away boilerplate and binary data, we provide the LLM with a high-density "context pack" that results in faster and more accurate summaries.

---