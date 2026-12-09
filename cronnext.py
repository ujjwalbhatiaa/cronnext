"""cronnext: compute upcoming run times for 5-field cron expressions.

Supports *, lists (1,2,3), ranges (1-5), steps (*/15, 10-30/5), month and
weekday names (jan, mon). Day-of-month and day-of-week follow the classic
cron rule: if both are restricted, a match on either one fires the job.
"""
from datetime import datetime, timedelta

MONTHS = {m: i + 1 for i, m in enumerate(
    "jan feb mar apr may jun jul aug sep oct nov dec".split())}
DAYS = {d: i for i, d in enumerate("sun mon tue wed thu fri sat".split())}
BOUNDS = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 6)]


def _num(tok, names):
    tok = tok.lower()
    if tok in names:
        return names[tok]
    return int(tok)


def _field(text, lo, hi, names=None):
    names = names or {}
    out = set()
    for part in text.split(","):
        step = 1
        if "/" in part:
            part, s = part.split("/")
            step = int(s)
            if step < 1:
                raise ValueError("step must be >= 1")
        if part == "*":
            a, b = lo, hi
        elif "-" in part:
            x, y = part.split("-")
            a, b = _num(x, names), _num(y, names)
        else:
            a = _num(part, names)
            b = hi if step > 1 else a
        if a < lo or b > hi or a > b:
            raise ValueError(f"value out of range: {part}")
        out.update(range(a, b + 1, step))
    return out


def parse(expr):
    parts = expr.split()
    if len(parts) != 5:
        raise ValueError("cron expression needs 5 fields")
    names = [None, None, None, MONTHS, DAYS]
    sets = [_field(p, lo, hi, n) for p, (lo, hi), n in zip(parts, BOUNDS, names)]
    if 7 in sets[4]:
        sets[4].add(0)
    sets[4] = {d for d in sets[4] if d <= 6}
    return sets, parts[2] != "*", parts[4] != "*"


def matches(expr, dt):
    (mi, ho, dom, mon, dow), dom_r, dow_r = parse(expr) if isinstance(expr, str) else expr
    wd = (dt.weekday() + 1) % 7
    if dt.minute not in mi or dt.hour not in ho or dt.month not in mon:
        return False
    if dom_r and dow_r:
        return dt.day in dom or wd in dow
    return dt.day in dom and wd in dow


def next_runs(expr, start, count=1):
    """Return the next `count` datetimes strictly after `start`."""
    parsed = parse(expr)
    t = start.replace(second=0, microsecond=0) + timedelta(minutes=1)
    out = []
    limit = t + timedelta(days=366 * 5)
    while len(out) < count and t < limit:
        if matches(parsed, t):
            out.append(t)
        t += timedelta(minutes=1)
    return out
