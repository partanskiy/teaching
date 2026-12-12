"""Check handout tasks against the course bank or a published municipal paper."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def validate_task(item, manifest, tasks, lessons, supplemental, *, verify_pdf=True):
    lesson = lessons[item['programme_module']]
    if item['id'] not in tasks and manifest.get('kind') == 'thematic' and item.get('source_event') == 'vsosh_municipal_math':
        events = json.loads((ROOT / 'data/calendar.json').read_text())['events']
        source = item['official_statement']
        for event in events:
            materials = event.get(f"grade_{manifest['grade']}_materials", {})
            if (event['event'] == item['source_event'] and event['region'] == 'Москва'
                    and event['date'] <= manifest['date'] and source['url'] == materials.get('official_tasks_url')
                    and source['path'] == materials.get('local_path') and source['page'] > 0
                    and source['sha256'] == materials['sha256']):
                if not verify_pdf or hashlib.sha256((ROOT / source['path']).read_bytes()).hexdigest() == materials['sha256']:
                    return
        raise ValueError('Municipal problem must reference the verified paper for this grade')
    task = tasks[item['id']]
    if supplemental and (task['grade'] != manifest['grade'] or (task['competition'], task['stage'])
                         not in [('vsosh', 'regional'), ('mosh', 'main')]):
        raise ValueError('Additional selection must use official tasks of its grade')
    if task['reserve'] or (not supplemental and item['id'] not in lesson['classroom'] + lesson['homework']):
        raise ValueError('Session task must belong to its module and not be reserved')
