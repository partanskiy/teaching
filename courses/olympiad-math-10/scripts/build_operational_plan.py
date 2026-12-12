#!/usr/bin/env python3
"""Link a realistic session calendar to the shared annual programme and tasks."""
import json
from datetime import date, timedelta
from pathlib import Path

from session_tasks import validate_task

ROOT = Path(__file__).resolve().parents[1]


def read(name):
    return json.loads((ROOT / 'data' / name).read_text())


def display(value):
    return date.fromisoformat(value).strftime('%d.%m.%Y')


def main():
    plan = read('operational-plan.json')
    lessons = {lesson['number']: lesson for lesson in read('lessons.json')}
    tasks = {task['id']: task for task in read('tasks.json')}
    start = date.fromisoformat(plan['first_regular_session'])
    end = date.fromisoformat(plan['last_regular_saturday'])
    holidays = [(date.fromisoformat(p['start']), date.fromisoformat(p['end']))
                for p in plan['holiday_periods']]
    saturdays = []
    current = start
    while current <= end:
        if current.weekday() != 5:
            raise ValueError('The calendar must start on a Saturday')
        saturdays.append(current)
        current += timedelta(days=7)
    blocked = [d for d in saturdays if any(a <= d <= b for a, b in holidays)]
    battles = {date.fromisoformat(d) for d in plan['mathematical_battle_dates']}
    other_cancelled = {date.fromisoformat(d) for d in plan['other_cancelled_dates']}
    cancellations = (battles | other_cancelled) & set(saturdays)
    available = [d for d in saturdays if d not in blocked and d not in cancellations]
    slots = plan['slots']
    if [date.fromisoformat(s['date']) for s in slots] != available:
        raise ValueError('Candidate dates must match Saturdays outside holidays and known cancellations')
    if any(s['module'] not in lessons for s in slots):
        raise ValueError('Unknown programme module')
    if any(s['priority'] not in ['core', 'milestone', 'buffer'] for s in slots):
        raise ValueError('Unknown session priority')
    prepared_sessions = {}
    continuation_sessions = {}
    for slot in slots:
        if slot.get('route_file'):
            route_path = ROOT / slot['route_file']
            route = json.loads(route_path.read_text())
            if route['date'] != slot['date'] or route['minutes'] != lessons[slot['module']]['minutes']:
                raise ValueError('Continuation date or duration differs from the calendar')
            available_tasks = set()
            available_modules = set()
            for handout in route['handouts']:
                manifest = json.loads((route_path.parent / handout['manifest']).read_text())
                items = {item['number']: item for item in manifest['tasks']}
                solved = set(manifest.get('outcome', {}).get('solved_numbers', []))
                for number in handout['available_numbers']:
                    item = items[number]
                    if tasks[item['id']]['reserve'] or number in solved:
                        raise ValueError('Continuation must not use reserved or already solved tasks as new')
                    available_tasks.add(handout['code'] + str(number))
                    available_modules.add(item['programme_module'])
            if set(route['programme_modules']) != available_modules:
                raise ValueError('Continuation module list differs from the available tasks')
            for key in ['priority_order', 'next_if_time', 'longer_follow_up']:
                if not set(route[key]) <= available_tasks:
                    raise ValueError('Continuation priority refers to an unavailable task')
            continuation_sessions[slot['date']] = route
        if not slot.get('session_file'):
            continue
        session = json.loads((ROOT / slot['session_file']).read_text())
        if session['date'] != slot['date'] or session['minutes'] != lessons[slot['module']]['minutes']:
            raise ValueError('Prepared session date or duration differs from the calendar')
        selected = session['tasks']
        if len({item['id'] for item in selected}) != len(selected):
            raise ValueError('Prepared session tasks must be distinct')
        if [item['number'] for item in selected] != list(range(1, len(selected) + 1)):
            raise ValueError('Prepared session task numbers must be consecutive')
        if set(session['programme_modules']) != {item['programme_module'] for item in selected}:
            raise ValueError('Prepared session module list differs from its tasks')
        for item in selected:
            validate_task(item, session, tasks, lessons, session.get('kind') == 'thematic', verify_pdf=False)
        prepared_sessions[slot['date']] = session
    core = [s for s in slots if s['priority'] != 'buffer']
    remaining_battles = max(plan['mathematical_battle_saturdays_estimate']
                            - len(battles & set(saturdays)), 0)
    capacity = len(available) - remaining_battles
    if len(core) > capacity:
        raise ValueError('The core sequence exceeds the estimated capacity; reduce or move sessions')
    calendar = read('calendar.json')
    module_dates = {s['module']: date.fromisoformat(s['date']) for s in slots}
    for constraint in plan['preparation_constraints']:
        event = next(e for e in calendar['events'] if e['event'] == constraint['event']
                     and e['region'] == constraint['region'])
        if event['status'] in ['published', 'planned'] and event.get('date'):
            deadline = date.fromisoformat(event['date'])
            late = [m for m in constraint['modules'] if module_dates[m] >= deadline]
            if late:
                raise ValueError(f"Preparation for {event['event']} must finish before {deadline}; "
                                 f"move modules {late}")

    def problem(task_id, solutions=False):
        t = tasks[task_id]
        roles = ['solutions', 'criteria', 'combined'] if solutions else ['tasks', 'shared_statement', 'combined']
        source = next((s for role in roles for s in t['sources'] if s['role'] == role), t['sources'][0])
        return f"[{task_id}](../{source['path']}#page={source['page']})"

    current_session = plan.get('latest_prepared_session', plan.get('current_session', plan['updated_on']))
    event_names = {
        'vsosh_municipal_math': 'Муниципальный этап Москвы для 10-11 классов',
        'vsosh_regional_math': 'Региональный этап',
        'mosh_math': 'МОШ для 10 класса',
    }
    calendar_lines = []
    for event in calendar['events']:
        if event['event'] not in event_names or event['region'] not in ['Москва', 'Россия']:
            continue
        if not event.get('date'):
            continue
        when = display(event['date'])
        if event.get('second_day'):
            when += ' и ' + display(event['second_day'])
        if event.get('time_start'):
            when += ', ' + event['time_start']
        status = 'планируется' if event['status'] == 'planned' else 'подтверждено'
        calendar_lines.append(f"{event_names[event['event']]}: {when} ({status}).")
    calendar_summary = ' '.join(calendar_lines)

    regional_start = next(e['date'] for e in calendar['events']
                          if e['event'] == 'vsosh_regional_math' and e['region'] == 'Россия')
    before_regional = [s for s in slots if plan['route_agreed_on'] <= s['date'] < regional_start]
    regional_minutes = sum(lessons[s['module']]['minutes'] for s in before_regional)
    intro = [
        f"Согласовано {display(plan['route_agreed_on'])}. Одна пара 90 минут по субботам.",
        plan['required_work_policy'],
        plan['unfinished_handouts_policy'],
        calendar_summary,
        f"Число занятий с даты согласования до первого тура равно {len(before_regional)} "
        f"({regional_minutes} минут). " + ', '.join(display(s['date']) for s in before_regional)
        + '. ' + plan['winter_break_note'],
        f"Даты условны до подтверждения матбоёв. С учётом каникул и известных отмен доступно {len(available)} пар "
        f"за год. После ожидаемых матбоёв останется около {capacity}. Подтверждено занятий: "
        f"{len(plan['completed_regular_sessions'])}. Формальная программа сохраняет 34 темы и 68 академических часов.",
    ]
    route_text = '# Согласованный маршрут 2026/2027\n\n' + '\n\n'.join(intro)
    route_text += '\n\n| Дата | Работа |\n| --- | --- |\n'
    for slot in slots:
        if not (plan['route_agreed_on'] <= slot['date'] < '2027-03-14'):
            continue
        title = slot.get('title', lessons[slot['module']]['title'])
        route_text += f"| {display(slot['date'])} | {title} |\n"
    route_text += ('\n' + plan['cancellation_policy'] + '\n\n' + plan['after_mosh_focus']
                   + '\n\n[Данные календаря](../data/operational-plan.json). '
                   '[Источники сроков](../research/calendar.md). '
                   f"[Каникулы лицея]({plan['school_calendar_source']}).\n")
    (ROOT / 'course/route-2026-2027.md').write_text(route_text)

    text = '# Рабочий календарь и материалы\n\n' + '\n\n'.join(intro)
    text += ('\n\n[Краткий согласованный маршрут](route-2026-2027.md). '
             f"[Последний готовый листок](sessions/{current_session}/student.pdf).\n\n")
    text += '| Дата | Работа | Статус | Материалы |\n| --- | --- | --- | --- |\n'
    labels = {'core': 'Основа', 'milestone': 'Тур или разбор', 'buffer': 'Резерв'}
    for slot in slots:
        lesson = lessons[slot['module']]
        title = slot.get('title', lesson['title'])
        if slot['date'] in continuation_sessions:
            route = continuation_sessions[slot['date']]
            title = route['title']
            directory = Path(slot['route_file']).parent.relative_to('course').as_posix()
            material = f"[план и результат]({directory}/teacher.md)"
        elif slot['date'] in prepared_sessions:
            session = prepared_sessions[slot['date']]
            directory = Path(slot['session_file']).parent.relative_to('course').as_posix()
            title = session['title']
            material = (f"[{len(session['tasks'])} задач]({directory}/student.pdf); "
                        f"[материалы преподавателя]({directory}/teacher.md)")
        else:
            material = '; '.join(problem(t) for t in lesson['classroom'])
        status = {'held': 'проведено', 'ready': 'подготовлено', 'proposed': 'условная дата'}[slot['status']]
        text += f"| {display(slot['date'])} | {title} | {labels[slot['priority']]}, {status} | {material} |\n"
    text += ('\nКаникулы: ' + ', '.join(display(str(d)) for d in blocked) + '.\n\n'
             + plan['cancellation_policy'] + '\n\n' + plan['after_mosh_focus'] + '\n\n')
    for session_date, route in continuation_sessions.items():
        outcome = route.get('outcome', {})
        if outcome.get('status') != 'held':
            continue
        solved_refs = outcome['solved_task_refs']
        available_refs = [h['code'] + str(n) for h in route['handouts']
                          for n in h['available_numbers']]
        if len(solved_refs) != len(set(solved_refs)) or not set(solved_refs) <= set(available_refs):
            raise ValueError('Continuation outcome must refer to distinct available tasks')
        text += (f"{display(session_date)} разобраны {', '.join(solved_refs)}. "
                 f"[Фактический результат](sessions/{session_date}/plan.json).\n\n")
    text += ('Подготовленная или выданная задача не считается решённой. '
             'Фактические результаты записываются в outcome занятия. '
             '[Источники сроков](../research/calendar.md).\n')
    (ROOT / 'course/operational-plan.md').write_text(text)
    print(f'Operational calendar: {len(available)} candidate Saturdays, {len(core)} core sessions, '
          f'{len(blocked)} holiday Saturdays')


if __name__ == '__main__':
    main()
