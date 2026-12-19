# SentinelLog v0.1

A Python command-line exercise for SOC trainees. Count valid login events and rank source IPs by failed attempts. The included log is synthetic.

## Run

Use Python 3.10+ with no external packages. On Windows, double-click Start.cmd or run `py -3 main.py`. On Kali Linux, run `python3 main.py` from the project directory.

To read another file, run `python3 main.py path/to/login.log`. Run tests with `python3 -m unittest -v`.

## What counts as an event?

Each UTF-8 line contains five whitespace-separated fields, for example:

```text
09:00:05 Login Failed Admin 192.168.1.50
```

Use a 24-hour time, the word Login, either Success or Failed, a single-token username and an IPv4 or IPv6 address. Blank lines are ignored. Invalid lines count as skipped and do not affect totals.

## Investigate the sample

The four events contain one success and three failures from 192.168.1.50. Repetition warrants review but does not prove an attack. The tool does not correlate time windows or parse native Windows or Linux logs.

**Try it** — Copy samples/login.log to practice.log and change the final Failed to Success. Expect two successes and two failures, with the same total of four. Keep real logs out of version control.

