from datetime import datetime
import heapq


IMPORTANCE_MAP = {
    "exam": 3.0,
    "assignment": 2.0,
    "general": 1.0,
}

DIFFICULTY_MAP = {
    "easy": 1.0,
    "medium": 1.2,
    "hard": 1.5,
}


def calculate_priority_score(task, now=None):
    """Compute priority score exactly as required in spec."""
    now = now or datetime.utcnow()
    hours_remaining = max((task.deadline - now).total_seconds() / 3600.0, 0.5)
    urgency = 1.0 / max(hours_remaining, 0.5)
    importance = IMPORTANCE_MAP.get(task.priority_type, 1.0)
    difficulty = DIFFICULTY_MAP.get(task.difficulty, 1.0)
    estimated_hours = max(float(task.estimated_hours), 0.5)
    return (urgency * importance * difficulty) / estimated_hours


def build_priority_heap(tasks, now=None):
    """Build max-priority behavior over heapq using negative score."""
    heap = []
    for task in tasks:
        score = calculate_priority_score(task, now=now)
        task.priority_score = score
        heapq.heappush(heap, (-score, task.id, task))
    return heap
