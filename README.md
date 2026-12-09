# cronnext

Small, dependency-free Python module that computes the next run times for standard 5-field cron expressions.

```python
from datetime import datetime
from cronnext import next_runs

next_runs("*/15 * * * *", datetime(2026, 12, 9, 8, 14), 3)
# 08:15, 08:30, 08:45
```

## Supported syntax

- `*`, lists (`1,2,3`), ranges (`1-5`), steps (`*/15`, `10-30/5`)
- Month names (`jan-mar`) and weekday names (`mon`)
- Classic cron rule: when both day-of-month and day-of-week are restricted, a match on either one fires the job

## API

- `parse(expr)` validates an expression and returns its field sets
- `matches(expr, dt)` tells whether a datetime fires the expression
- `next_runs(expr, start, count=1)` returns the next `count` datetimes strictly after `start`

## Tests

```
pip install pytest
pytest
```
