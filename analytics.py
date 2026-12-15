"""Event-date metrics calculated from persistent unique events."""
from collections import Counter
from datetime import date
from storage import timeline

def summarize(rows):
    monthly = Counter(r[0][:7] for r in rows)
    categories = Counter(r[1] for r in rows)
    dates = {kind: min(date.fromisoformat(r[0]) for r in rows if r[1] == kind) for kind in categories}
    gap = None
    if 'adoption' in dates and 'entry_into_force' in dates:
        gap = (dates['entry_into_force'] - dates['adoption']).days
    return {'unique_events':len(rows), 'monthly':dict(sorted(monthly.items())), 'categories':dict(categories), 'adoption_to_force_days':gap}

if __name__ == '__main__':
    import json, sys
    print(json.dumps(summarize(timeline(sys.argv[1] if len(sys.argv)>1 else 'demo.db')), indent=2))
