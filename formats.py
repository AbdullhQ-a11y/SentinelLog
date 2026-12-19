"""Input adapters. Normalize explicit offsets to UTC, leave naive clocks as given."""
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

SSH = re.compile(r'sshd(?:-session)?(?:\[\d+\])?:\s+(Failed|Accepted) '
                 r'(?:password|publickey|keyboard-interactive(?:/pam)?) for '
                 r'(?:invalid user )?(\S+) from (\S+)\s+port \d+')
MONTHS = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()


def timestamp(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo:
        dt = dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def parse(line):
    if 'sshd' in line and (match := SSH.search(line)):
        parts = line.split()
        if parts[0] in MONTHS:
            clock = datetime.strptime(parts[2], '%H:%M:%S')
            dt = clock.replace(year=2000, month=MONTHS.index(parts[0])+1, day=int(parts[1]))
        else:
            dt = timestamp(parts[0])
        result, user, source = match.groups()
        return dt, 'Success' if result == 'Accepted' else 'Failed', user, source, 'Linux'
    clock, kind, result, user, source = line.split()
    if kind != 'Login' or result not in ('Success', 'Failed') or len(clock) != 8:
        raise ValueError
    return datetime.strptime(clock, '%H:%M:%S'), result, user, source, 'Demo'


def windows(event):
    code = event.findtext('./{*}System/{*}EventID')
    result = {'4624': 'Success', '4625': 'Failed'}[code]
    created = event.find('./{*}System/{*}TimeCreated')
    if created is None:
        raise ValueError
    fields = {n.get('Name'): n.text for n in event.findall('./{*}EventData/{*}Data')}
    return (timestamp(created.attrib['SystemTime']), result, fields['TargetUserName'],
            fields['IpAddress'], 'Windows')


def records(text):
    if text.lstrip().startswith('<'):
        if '<!DOCTYPE' in text or '<!ENTITY' in text:
            raise ValueError('XML declarations not supported')
        try:
            root = ET.fromstring(text)
        except ET.ParseError as err:
            raise ValueError('Invalid XML') from err
        if root.tag.split('}')[-1] not in ('Event', 'Events'):
            raise ValueError('Expected Event or Events')
        items = [root] if root.tag.split('}')[-1] == 'Event' else root
        decoder = windows
    else:
        items = text.splitlines()
        decoder = parse
    for index, item in enumerate(items, 1):
        if isinstance(item, str) and not item.strip():
            continue
        try:
            yield index, decoder(item)
        except (KeyError, ValueError, TypeError, OverflowError):
            yield index, None

