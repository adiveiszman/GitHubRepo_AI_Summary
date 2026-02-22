from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from dotenv import load_dotenv
import uvicorn

# Initialization
load_dotenv()

from models.schemas import RepoRequest, SummaryResponse, ErrorResponse
from services.github import get_repo_context
from services.llm import summarize_repo

app = FastAPI(
    title="GitHub Repo Summarizer",
    description="API for high-level technical analysis of GitHub repositories.",
    version="1.0.0"
)

@app.get("/", status_code=status.HTTP_200_OK)
async def health_check():
    return {"status": "online"}

@app.post("/summarize", response_model=SummaryResponse, responses={400: {"model": ErrorResponse}, 500: {"model": ErrorResponse}})
async def summarize(request: RepoRequest):
    try:
        repo_context = await get_repo_context(request.github_url)
        summary_data = await summarize_repo(repo_context)
        
        if "error" in summary_data:
             return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"error": summary_data["error"]})

        return summary_data

    except ValueError as e:
        return JSONResponse(status_code=status.HTTP_400_BAD_REQUEST, content={"error": str(e)})
    except Exception as e:
        return JSONResponse(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, content={"error": f"Internal Error: {str(e)}"})

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
