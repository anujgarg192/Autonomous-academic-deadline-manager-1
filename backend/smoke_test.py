import json
import time
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from urllib.request import HTTPCookieProcessor


BASE = "http://127.0.0.1:5000"


def call(opener, method, path, payload=None):
    data = None
    headers = {}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(f"{BASE}{path}", data=data, method=method, headers=headers)
    with opener.open(req, timeout=20) as resp:
        raw = resp.read().decode("utf-8")
        return resp.status, json.loads(raw) if raw else {}


def run():
    jar = CookieJar()
    opener = urllib.request.build_opener(HTTPCookieProcessor(jar))
    username = f"user{int(time.time())}"
    results = []
    task_id = None

    def step(name, fn):
        try:
            detail = fn()
            results.append({"step": name, "ok": True, "detail": detail})
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", errors="ignore")
            results.append({"step": name, "ok": False, "detail": f"HTTP {e.code}: {body}"})
        except Exception as e:
            results.append({"step": name, "ok": False, "detail": str(e)})

    step("register", lambda: call(opener, "POST", "/api/auth/register", {
        "username": username,
        "password": "test123",
        "available_hours": 6
    })[1].get("message", "ok"))

    step("auth_me", lambda: call(opener, "GET", "/api/auth/me")[1].get("username", "unknown"))

    def create_task():
        nonlocal task_id
        _, data = call(opener, "POST", "/api/tasks", {
            "title": "Smoke Task",
            "deadline": time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() + 20 * 3600)),
            "estimated_hours": 2,
            "priority_type": "assignment",
            "difficulty": "medium",
        })
        if data.get("tasks"):
            task_id = data["tasks"][0]["id"]
        return f"tasks={len(data.get('tasks', []))}, schedule={len(data.get('schedule', []))}"

    step("create_task_replan", create_task)
    step("list_tasks", lambda: f"count={len(call(opener, 'GET', '/api/tasks')[1])}")
    step("schedule_today", lambda: f"today_blocks={len(call(opener, 'GET', '/api/schedule/today')[1].get('today_schedule', []))}")
    step("schedule_week", lambda: f"week_blocks={len(call(opener, 'GET', '/api/schedule/week')[1].get('schedule', []))}")
    step("schedule_simulate", lambda: f"sim_blocks={len(call(opener, 'POST', '/api/schedule/simulate', {'mode': 'reduce_hours', 'available_hours': 4})[1].get('schedule', []))}")
    step("analytics", lambda: f"rows={len(call(opener, 'GET', '/api/analytics')[1])}")

    def explain():
        if not task_id:
            return "skipped(no task)"
        return "ok" if "explanation" in call(opener, "GET", f"/api/llm/explain/{task_id}")[1] else "missing"

    step("llm_explain", explain)
    step("llm_briefing", lambda: f"cached={call(opener, 'GET', '/api/llm/briefing')[1].get('cached')}")

    def complete():
        if not task_id:
            return "skipped(no task)"
        return f"tasks={len(call(opener, 'PATCH', f'/api/tasks/{task_id}/complete')[1].get('tasks', []))}"

    step("complete_task_replan", complete)
    step("logout", lambda: call(opener, "POST", "/api/auth/logout")[1].get("message", "ok"))

    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    run()
