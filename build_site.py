"""Build a self-contained static website from the repository data."""
import json
import shutil
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DATASETS=('historical_comparison.json','research_events.json')
def build(destination=None):
    out=Path(destination) if destination else ROOT/'dist'
    out.mkdir(parents=True,exist_ok=True)
    for name in ('index.html','style.css','app.js'):
        shutil.copyfile(ROOT/'site'/name,out/name)
    (out/'data').mkdir(exist_ok=True)
    for name in DATASETS:
        source=ROOT/'data'/name
        rows=json.loads(source.read_text(encoding='utf-8'))
        if not isinstance(rows,list) or not rows:
            raise ValueError(f'Empty dataset: {name}')
        shutil.copyfile(source,out/'data'/name)
    return out
if __name__=='__main__':
    print('Website built:',build())
