import os

import aiohttp
from flask import Flask, request
from flask.json import jsonify

app = Flask(__name__)

active = False

BOT_ID = os.getenv("BOT_ID")


@app.route("/")
def test_browser():
    return "<p>Success</p>"


async def send_message(session, text):
    body = {"bot_id": BOT_ID, "text": text}

    async with session.post(
        "https://api.groupme.com/v3/bots/post", json=body
    ) as response:
        return await response.status


async def process_message(message):
    async with aiohttp.ClientSession() as session:
        text = message.get("text")

        if text == "!toggle":
            global active
            active = not active

            await send_message(session, f"Set status to: {active}")


async def process_pr(event):
    async with aiohttp.ClientSession() as session:
        if event.get("action") == "closed":
            pr_data = event.get("pull_request")

            if pr_data and pr_data.get("merged") and active:
                await send_message(
                    session,
                    f"Pull Request {pr_data.get('number')} has been merged! Update your branches with Git > Update Project!",
                )


@app.route("/github", methods=["POST"])
async def github_callback():
    data = request.get_json()

    if not data:
        return {"error": "Invalid JSON"}, 400

    await process_pr(data)

    return jsonify({"status": "success"})


@app.route("/groupme", methods=["POST"])
async def groupme_callback():
    data = request.get_json(silent=True)

    if not data:
        return {"error": "Invalid JSON"}, 400

    await process_message(data)

    return jsonify({"status": "success"})
