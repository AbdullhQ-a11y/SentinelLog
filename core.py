"""Normalize events and build the selected case summary."""
from collections import Counter
from formats import records
from ipaddress import ip_address

LIMIT = 4 * 1024 * 1024


from rules import detect


def report(raw):
    if len(raw) > LIMIT:
        raise ValueError('Maximum file size is 4 MiB.')
    events = []
    skipped = 0
    for number, record in records(raw.decode('utf-8-sig')):
        try:
            moment, result, user, source, system = record
            if '%' in source or not user or len(user) > 128:
                raise ValueError
            address = ip_address(source)
        except (ValueError, KeyError, TypeError, OverflowError):
            skipped += 1
            continue
        events.append(dict(time=moment.isoformat(), result=result, user=user,
                           ip=str(getattr(address, 'ipv4_mapped', None) or address),
                           system=system, line=number))
        if len(events) > 10000:
            raise ValueError('Maximum 10,000 events per case.')
    events.sort(key=lambda e: e['time'])
    failed = Counter(e['ip'] for e in events if e['result'] == 'Failed')
    return dict(events=events, skipped=skipped, failed=sum(failed.values()),
                sources=failed.most_common(), alerts=detect(events))

