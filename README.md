# SentinelLog 1.0

A local Python dashboard for investigating login activity. It normalizes sample, Windows and Linux authentication records, correlates failures with later successes and keeps analyst-selected snapshots in SQLite. Runs on the Python standard library.

[Incident report · PDF](incident.pdf) · [Arabic walkthrough](GUIDE-AR.md) · [Detection notes](ATTACK.md) · [Synthetic incident](samples/incident.txt)

## Reproduce a five-minute investigation

Open **Incident**. Search for **sara**. Six records match. The most recent record appears first.

| Source | Time | Evidence | Triage |
| --- | --- | --- | --- |
| 203.0.113.7 | 09:00–09:03 | Five failures, threshold crossed at line 8 | Medium |
| 203.0.113.7 | 09:04 | A previously targeted account signed in, line 9 | High |
| 192.0.2.23 | 08:59–09:08 | Two independent failures | No threshold alert |

The full case contains 12 events, 7 failures, 5 successes and 2 alerts. Validate the source, device and user before concluding an account was compromised.

## Quick start

Extract the archive first. Use Python 3.10+ and a modern browser. No pip install is required.

- Windows: double-click **Start.cmd** or run **py -3 server.py**.
- Linux: run **python3 server.py** from the repository directory.
- Keep the terminal open. Use the URL printed after Ready if a browser does not launch. Ctrl+C stops the local service.
- **Practice.cmd** retains the original terminal exercise. The original CLI is also available via **python3 main.py samples/login.log**.

## Workflow

1. Select a sample or import a UTF-8 file up to 4 MiB and 10,000 accepted records. Blank lines are ignored. Unsupported entries are counted as skipped.
2. Review alert evidence, the 20-bin timeline and the five most frequent failure sources. The alert line refers to a source line or XML event ordinal.
3. Search by username or IP and filter by outcome. These filters apply to the table and CSV. JSON exports the full case. Print includes the summary, alerts and current event page (25 rows).
4. **Save locally** writes one snapshot to ~/.sentinellog/history.sqlite3. The selector shows the latest 50. Snapshots persist without automatic expiration and are not encrypted.
5. **Watch file** in Edge or Chrome checks a selected file about every two seconds. A changed size or modification time triggers a fresh scan. Pause stops monitoring. For a path that rotates or browsers without a file picker, launch **python3 server.py --watch samples/practice.log**. This reopens the path and compares file hashes. Each refresh replaces the current view.

## Formats and scope

| Input | Supported subset | Sample |
| --- | --- | --- |
| Training text | HH:MM:SS Login Success/Failed username IP | [Original](samples/login.log) |
| Linux | sshd Failed / Accepted password, publickey and keyboard-interactive with IP and port | [SSH](samples/linux.txt) |
| Windows Security | Event or Events XML with EventID 4624/4625, SystemTime, TargetUserName and IpAddress | [XML](samples/windows.xml) |

Binary EVTX is unsupported. Use one host and consistent clock per file. Explicit offsets become UTC. Naive timestamps retain their source clock. For sorting, JSON uses 1900 for time-only demos and 2000 for yearless syslog. Avoid crossing midnight with time-only logs or New Year with yearless data.

Five failures within an inclusive 300-second window for one system type and IP create a medium alert. A success for an account among those failures inside the active window creates a high alert and clears that sequence. Successes from 00:00 until 06:00 exclusive also create a low alert. Shared IPs and legitimate retries can trigger alerts. This is a training monitor for small files. Keep it on loopback and use only authorized data.

## Tests and version history

Run **python3 -m unittest -v**. Tests use temporary files and isolated SQLite databases. The sample PDF was exported in Microsoft Edge on Windows. Linux-format parsing was exercised with synthetic logs.

| Version | Change |
| --- | --- |
| 0.1 | Terminal login counter |
| 0.2 | Local dashboard and upload |
| 0.3 | Sliding-window correlation |
| 0.4 | SQLite case history |
| 0.5 | Linux and Windows adapters |
| 0.6 | Severity and off-hours checks |
| 0.7 | ATT&CK mapping |
| 0.8 | File monitoring |
| 1.0 | Search, pagination, exports, browser checks and documentation |

References: [Windows 4624](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4624), [Windows 4625](https://learn.microsoft.com/en-us/windows/security/threat-protection/auditing/event-4625), [MITRE ATT&CK T1110](https://attack.mitre.org/techniques/T1110/).
