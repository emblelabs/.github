"""Single sequential attempt. The parent observes stdout but never replays it to a worker."""
import json
import os
import sqlite3
import sys

from tracker import Client, USER, require


def emit(**event):
    print(json.dumps(event), flush=True)


def run(port, token, project, key, policy, stop):
    client = Client(port, token)
    db = sqlite3.connect("requests.sqlite")
    (title, receipt), = db.execute(
        "SELECT title, receipt FROM approved WHERE project = ? AND request_id = ?", (project, key))
    require(receipt is None, "Request already acknowledged")
    url = f"/repos/{USER}/{project}/issues"
    body = "Request " + key
    found = []
    if policy == "reconcile":
        # All issues fit on the first page in this isolated example.
        rows = client.request("GET", url + "?state=all&type=issues")
        found = [r for r in rows if r["body"] == body]
        require(len(found) <= 1 and all(r["title"] == title for r in found), "Needs manual review")
        emit(checked="all", matched=[r["number"] for r in found])
    else:
        require(policy == "blind", "Unexpected policy")
    if found:
        ticket, = found
    else:
        if stop == "before":
            os._exit(71)
        ticket = client.request("POST", url, {"title": title, "body": body}, 201)
        emit(status=201, number=ticket["number"])
        if stop == "after":
            os._exit(72)
    with db:
        db.execute("UPDATE approved SET receipt = ? WHERE project = ? AND request_id = ?",
                   (ticket["number"], project, key))
    db.close()
    emit(receipt=ticket["number"])


if __name__ == "__main__":
    run(**json.load(sys.stdin))
