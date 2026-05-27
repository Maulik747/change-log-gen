from fastapi import FastAPI, Request, Response
import uvicorn

app = FastAPI()


@app.post("/webhook")
async def github_webhook(request: Request):

    # Parse JSON payload
    data = await request.json()

    # Get GitHub event type
    github_event = request.headers.get("x-github-event")

    # Handle push events
    if github_event == "push":

        repository = data.get("repository", {}).get("full_name")
        pusher = data.get("pusher", {}).get("name")

        print(f"Push event received for repository: {repository}")
        print(f"Pushed by: {pusher}")

        # Get commits list
        commits = data.get("commits", [])

        print(f"Total commits: {len(commits)}")

        # Print commit messages
        for commit in commits:
            commit_id = commit.get("id")[:7]
            author = commit.get("author", {}).get("name")
            message = commit.get("message")

            print("---------------------------------")
            print(f"Commit: {commit_id}")
            print(f"Author: {author}")
            print(f"Message: {message}")

    else:
        print(f"Unhandled event: {github_event}")

    # Acknowledge receipt
    return Response(content="Accepted", status_code=202)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=3000)