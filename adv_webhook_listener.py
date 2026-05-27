from fastapi import FastAPI, Request, Response
import uvicorn
import requests
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

GITHUB_TOKEN = os.getenv("github_token")


@app.post("/webhook")
async def github_webhook(request: Request):

    data = await request.json()

    github_event = request.headers.get("x-github-event")

    if github_event == "push":

        repository = data.get("repository", {}).get("full_name")

        # Latest commit only
        commit = data.get("head_commit", {})

        commit_sha = commit.get("id")
        commit_id = commit_sha[:7]

        author = commit.get("author", {}).get("name")
        message = commit.get("message")

        print("---------------------------------")
        print(f"Latest Commit: {commit_id}")
        print(f"Author: {author}")
        print(f"Message: {message}")

        # Changed files from webhook payload
        added = commit.get("added", [])
        modified = commit.get("modified", [])
        removed = commit.get("removed", [])

        print("\nAdded files:")
        for file in added:
            print(f"  + {file}")

        print("\nModified files:")
        for file in modified:
            print(f"  * {file}")

        print("\nRemoved files:")
        for file in removed:
            print(f"  - {file}")

        # ----------------------------------
        # Fetch actual code diffs (patches)
        # ----------------------------------

        url = f"https://api.github.com/repos/{repository}/commits/{commit_sha}"
       
        print(f"\nFetching commit details from GitHub API: {url}")
        headers = {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {GITHUB_TOKEN}"
        }

        response = requests.get(url, headers=headers)

        if response.status_code == 200:

            commit_data = response.json()

            print("\nFile diffs:\n")

            for file in commit_data.get("files", []):

                filename = file.get("filename")
                status = file.get("status")
                patch = file.get("patch", "No patch available")

                print("---------------------------------")
                print(f"File: {filename}")
                print(f"Status: {status}")

                print("\nPatch:")
                print(patch)

        else:
            print(f"GitHub API error: {response.status_code}")

    return Response(content="Accepted", status_code=202)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3000)