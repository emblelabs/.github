"""Read only the messages returned by n8n's two Remove Duplicates branches."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from tracker import require

VERSION = "2.50.20"
SHA = "20865713bdda69df2ec8a569815216d7aecb822abe083b23e88104f8ac39534c"


def deliver(n8n):
    binary = shutil.which(n8n)
    require(binary, "Supply the path to n8n.")
    cli = [str(Path(binary).absolute())]
    if sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").exists():
        cli = ["/usr/bin/sandbox-exec", "-p", "(version 1)(allow default)(deny network*)"] + cli
    data = Path(__file__).with_name("deliveries.json").read_bytes()
    require(hashlib.sha256(data).hexdigest() == SHA, "Use the pinned, inactive, offline workflow.")
    flow = json.loads(data)
    flow["id"] = "embleRetryDemo01"
    with tempfile.TemporaryDirectory(prefix="emble-delivery-") as scratch:
        env = dict(PATH=os.environ["PATH"], HOME=scratch, TMPDIR=scratch, N8N_USER_FOLDER=scratch,
                   N8N_DIAGNOSTICS_ENABLED="false", N8N_VERSION_NOTIFICATIONS_ENABLED="false",
                   N8N_TEMPLATES_ENABLED="false", N8N_PERSONALIZATION_ENABLED="false",
                   N8N_COMMUNITY_PACKAGES_ENABLED="false", N8N_LOG_LEVEL="info",
                   N8N_LISTEN_ADDRESS="127.0.0.1", N8N_EXPRESSION_ENGINE="quickjs",
                   N8N_CODE_TASKS_BACKEND="sandbox", N8N_CODE_SANDBOX_URL="http://127.0.0.1:1",
                   N8N_CODE_SANDBOX_API_KEY="unused")

        def call(*args):
            return subprocess.run(cli + list(args), env=env, cwd=scratch, check=True, timeout=120,
                                  stdout=subprocess.PIPE, text=True).stdout

        require(call("--version").strip() == VERSION, f"Use n8n {VERSION}.")
        Path(scratch, "flow.json").write_text(json.dumps([flow]), encoding="utf-8")
        call("import:workflow", "--input=flow.json")
        raw = call("execute", "--id=" + flow["id"], "--rawOutput")

    lines = raw.splitlines()
    start = next(i for i, line in enumerate(lines) if line.strip() == "{")
    run = json.JSONDecoder().raw_decode("\n".join(lines[start:]))[0]
    require(run["finished"] and run["status"] == "success" and run["mode"] == "cli", "n8n failed")

    def items(name):
        node, = run["data"]["resultData"]["runData"][name]
        require(node["executionStatus"] == "success", name)
        return [item["json"] for item in node["data"]["main"][0]]

    sent = items("Split deliveries")
    require(all(set(r) == {"id", "employee_id", "message", "action"} for r in sent),
            "Unexpected inputs")
    outputs = {key: items("Keep one per " + key) for key in ("employee", "message")}
    for rows in outputs.values():
        require(all(r in sent for r in rows), "n8n changed a record")
    return sent, outputs
