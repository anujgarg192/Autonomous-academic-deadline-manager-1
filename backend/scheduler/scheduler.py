from __future__ import annotations

from collections import defaultdict
from copy import deepcopy
from datetime import datetime, timedelta, time
import heapq

from database import db
from models import Analytics, ScheduleBlock, Task, User
from scheduler.priority_engine import build_priority_heap


def task_to_dict(task: Task) -> dict:
    """Serialize a task model for API responses."""
    return {
        "id": task.id,
        "title": task.title,
        "deadline": task.deadline.isoformat(),
        "estimated_hours": task.estimated_hours,
        "priority_type": task.priority_type,
        "difficulty": task.difficulty,
        "status": task.status,
        "priority_score": task.priority_score,
    }


def schedule_to_dict(block: ScheduleBlock) -> dict:
    """Serialize a schedule block model for API responses."""
    end_dt = datetime.combine(block.scheduled_date, block.end_time)
    task_deadline = block.task.deadline if block.task else None
    return {
        "id": block.id,
        "task_id": block.task_id,
        "task_title": block.task.title if block.task else "",
        "priority_type": block.task.priority_type if block.task else "general",
        "difficulty": block.task.difficulty if block.task else "medium",
        "task_status": block.task.status if block.task else "pending",
        "task_deadline": task_deadline.isoformat() if task_deadline else None,
        "deadline_missed": bool(task_deadline and end_dt > task_deadline),
        "scheduled_date": block.scheduled_date.isoformat(),
        "start_time": block.start_time.strftime("%H:%M"),
        "end_time": block.end_time.strftime("%H:%M"),
        "is_simulation": block.is_simulation,
    }


def _make_block(task, day, start_dt, hours, simulation=False):
    """Create a transient block object used for planning."""
    end_dt = start_dt + timedelta(hours=hours)
    return {
        "task_id": task.id,
        "task_title": task.title,
        "priority_type": getattr(task, "priority_type", "general"),
        "difficulty": getattr(task, "difficulty", "medium"),
        "scheduled_date": day.date().isoformat(),
        "start_time": start_dt.strftime("%H:%M"),
        "end_time": end_dt.strftime("%H:%M"),
        "hours": round(hours, 2),
        "is_simulation": simulation,
        "deadline_missed": end_dt > task.deadline,
    }


def _run_scheduler(task_heap, available_hours_per_day, study_start_hour, simulation=False):
    """Generate time blocks from a priority heap."""
    blocks = []
    current_day = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    remaining_hours = float(available_hours_per_day)
    day_cursor = datetime.combine(current_day.date(), time(hour=study_start_hour, minute=0))
    remaining_per_task = {}

    while task_heap:
        _, _, task = heapq.heappop(task_heap)
        remaining_per_task.setdefault(task.id, float(task.estimated_hours))

        while remaining_per_task[task.id] > 0:
            if remaining_hours <= 0:
                current_day += timedelta(days=1)
                remaining_hours = float(available_hours_per_day)
                day_cursor = datetime.combine(current_day.date(), time(hour=study_start_hour, minute=0))

            slot_hours = min(remaining_hours, remaining_per_task[task.id])
            block = _make_block(task, current_day, day_cursor, slot_hours, simulation=simulation)
            blocks.append(block)

            day_cursor += timedelta(hours=slot_hours)
            remaining_hours -= slot_hours
            remaining_per_task[task.id] -= slot_hours

    return blocks


def _compute_overload(tasks, available_hours_per_day):
    """Compute overload state and postponement suggestions."""
    pending = [t for t in tasks if t.status == "pending"]
    if not pending:
        return {"overloaded": False, "hours_over": 0.0, "postpone_suggestions": []}

    now = datetime.utcnow()
    last_deadline = max(t.deadline for t in pending)
    days_until_last_deadline = max((last_deadline.date() - now.date()).days + 1, 1)
    total_required = sum(max(t.estimated_hours, 0.5) for t in pending)
    total_available = float(available_hours_per_day) * days_until_last_deadline

    if total_required <= total_available:
        return {"overloaded": False, "hours_over": 0.0, "postpone_suggestions": []}

    hours_over = total_required - total_available
    ranked = sorted(pending, key=lambda x: x.priority_score)
    postpone = []
    recovered = 0.0
    for task in ranked:
        if recovered >= hours_over:
            break
        recovered += max(task.estimated_hours, 0.5)
        postpone.append(task.title)

    return {
        "overloaded": True,
        "hours_over": round(hours_over, 2),
        "postpone_suggestions": postpone,
    }


def mark_missed_tasks(user_id):
    """Mark pending tasks as missed when deadline has passed."""
    now = datetime.utcnow()
    changed = False
    pending = Task.query.filter_by(user_id=user_id, status="pending").all()
    for task in pending:
        if task.deadline < now:
            task.status = "missed"
            changed = True

            row = Analytics.query.filter_by(user_id=user_id, date=now.date()).first()
            if not row:
                row = Analytics(
                    user_id=user_id,
                    date=now.date(),
                    tasks_completed=0,
                    tasks_missed=0,
                    hours_scheduled=0.0,
                    hours_completed=0.0,
                )
                db.session.add(row)
            row.tasks_missed = (row.tasks_missed or 0) + 1
    if changed:
        db.session.commit()


def replan_for_user(user: User, study_start_hour=15):
    """Run full dynamic replanning pipeline and persist schedule."""
    tasks = Task.query.filter_by(user_id=user.id, status="pending").all()
    heap = build_priority_heap(tasks)

    ScheduleBlock.query.filter_by(user_id=user.id, is_simulation=False).delete()
    db.session.flush()

    planned_blocks = _run_scheduler(
        task_heap=heap,
        available_hours_per_day=user.available_hours,
        study_start_hour=study_start_hour,
        simulation=False,
    )

    for item in planned_blocks:
        block = ScheduleBlock(
            user_id=user.id,
            task_id=item["task_id"],
            scheduled_date=datetime.fromisoformat(item["scheduled_date"]).date(),
            start_time=datetime.strptime(item["start_time"], "%H:%M").time(),
            end_time=datetime.strptime(item["end_time"], "%H:%M").time(),
            is_simulation=False,
        )
        db.session.add(block)

    db.session.commit()

    blocks = (
        ScheduleBlock.query.filter_by(user_id=user.id, is_simulation=False)
        .order_by(ScheduleBlock.scheduled_date.asc(), ScheduleBlock.start_time.asc())
        .all()
    )
    overload = _compute_overload(tasks, user.available_hours)
    return {
        "tasks": [task_to_dict(t) for t in Task.query.filter_by(user_id=user.id).order_by(Task.deadline.asc()).all()],
        "schedule": [schedule_to_dict(b) for b in blocks],
        **overload,
    }


def run_simulation(user: User, payload: dict, study_start_hour=15):
    """Run in-memory what-if simulation without DB writes."""
    tasks = Task.query.filter_by(user_id=user.id, status="pending").all()
    task_copies = deepcopy(tasks)
    available_hours = float(user.available_hours)

    mode = payload.get("mode")
    if mode == "add_task":
        fake = type("FakeTask", (), {})()
        fake.id = -999
        fake.title = payload.get("title", "Simulated task")
        fake.deadline = datetime.fromisoformat(payload.get("deadline"))
        fake.estimated_hours = max(float(payload.get("estimated_hours", 2.0)), 0.5)
        fake.priority_type = payload.get("priority_type", "general")
        fake.difficulty = payload.get("difficulty", "medium")
        fake.status = "pending"
        fake.priority_score = 0.0
        task_copies.append(fake)
    elif mode == "reduce_hours":
        available_hours = max(float(payload.get("available_hours", available_hours)), 0.5)
    elif mode == "skip_day":
        # Implemented by reducing total daily capacity on first day to 0.
        pass

    heap = build_priority_heap(task_copies)
    blocks = _run_scheduler(heap, available_hours, study_start_hour, simulation=True)

    if mode == "skip_day":
        # Move first day's blocks to next day to simulate no-study day.
        if blocks:
            first_day = blocks[0]["scheduled_date"]
            for b in blocks:
                if b["scheduled_date"] == first_day:
                    moved = datetime.fromisoformat(first_day) + timedelta(days=1)
                    b["scheduled_date"] = moved.date().isoformat()

    return {"schedule": blocks, **_compute_overload(task_copies, available_hours)}


def group_schedule_by_day(blocks):
    """Group schedule list by date for frontend week rendering."""
    grouped = defaultdict(list)
    for block in blocks:
        grouped[block["scheduled_date"]].append(block)
    return grouped
