'Assign each campaign to the profile containing its longest saved playtime.'
from collections import defaultdict
from html import escape
from pathlib import Path


def profile_name(source, path):
    folder = Path(path).parent.name or 'Spielkonto'
    return folder if source != 'Archiv' else f'{folder} (Archiv)'


def profile_playtime(entries):
    """Entries: seed, row, source, relative path, milliseconds, active counter."""
    best = {}
    for seed, row, source, path, milliseconds, active in entries:
        profile = profile_name(source, path)
        key = (seed, row['campaign_id'])
        # On ties prefer the live account, then the newest save and a deterministic path.
        priority = (active, milliseconds, source != 'Archiv', row['stamp'], path)
        if key not in best or priority > best[key][0]:
            best[key] = priority, profile

    totals = defaultdict(int)
    counts = defaultdict(int)
    for (_, milliseconds, *_), profile in best.values():
        totals[profile] += milliseconds
        counts[profile] += 1
    return [(profile, counts[profile], milliseconds) for profile, milliseconds in
            sorted(totals.items(), key=lambda item: (-item[1], item[0].casefold()))]


def render_ranking(profiles, format_milliseconds, *, grid=False):
    """Share table markup while retaining each game's timing and navigation semantics."""
    from shared.anno_gallery_widgets import template, text
    rows = []
    for index, (name, count, milliseconds) in enumerate(profiles, 1):
        identity = escape(name, quote=True)
        link = (f'<button type="button" data-profile="{identity}">{identity}</button>' if grid else
                f'<a href="#variant-filters" data-profile-filter="{identity}">{identity}</a>')
        rows.append(f'<tr><th scope="row">{index}</th><td>{link}</td><td>{count}</td>'
                    f'<td>{format_milliseconds(milliseconds)}</td></tr>')
    return template('profile_ranking.html', dict(ID='rangliste' if grid else 'profile-ranking',
                    TITLE=text('ranking.title'), NOTE=text('ranking.note1404' if grid else 'ranking.note'),
                    RANK=text('ranking.rank'), PROFILE=text('ranking.profile'), GAMES=text('ranking.games'),
                    TIME=text('ranking.time' if grid else 'ranking.timeFormat'), ROWS=''.join(rows)))


def ranking_html(profiles, format_duration):
    return render_ranking(profiles, lambda milliseconds: format_duration(milliseconds // 1000))
