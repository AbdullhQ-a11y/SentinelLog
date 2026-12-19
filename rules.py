from collections import defaultdict, deque
from datetime import datetime, timedelta

WINDOW = timedelta(minutes=5)


def detect(events):
    recent = defaultdict(deque)
    active = {}
    alerts = []
    for event in events:
        key = (event['system'], event['ip'])
        now = datetime.fromisoformat(event['time'])
        queue = recent[key]
        while queue and now - queue[0][0] > WINDOW:
            queue.popleft()
        if len(queue) < 5:
            active.pop(key, None)
        if event['result'] == 'Failed':
            queue.append((now, event['user']))
            if len(queue) >= 5 and key not in active:
                active[key] = dict(time=event['time'], ip=event['ip'], system=event['system'],
                                   reason='Repeated failures', line=event['line'])
                alerts.append(active[key])
        elif key in active and any(user == event['user'] for _, user in queue):
            alerts.append(dict(time=event['time'], ip=event['ip'], system=event['system'],
                               reason='Success after failures', line=event['line']))
            queue.clear()
            active.pop(key)
    return alerts

