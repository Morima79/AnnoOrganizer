"""Preflight all configured games before starting a sequence of gallery jobs."""
from dataclasses import dataclass

from desktop.settings_store import GAMES, ROOT
from shared.anno_execution import prepare_execution
from shared.anno_output_lock import canonical, output_paths, overlaps


class BatchError(ValueError):
    """A combined update could not be prepared or started."""


@dataclass(frozen=True)
class GalleryJob:
    game: str
    action: str
    document: object


@dataclass(frozen=True)
class GalleryPlan:
    jobs: tuple
    skipped: tuple


def has_game_installation(view):
    installation = view.path('game_data')
    marker = 'config.rda' if view.game == 'anno117' else 'data0.rda'
    return installation is not None and (installation / marker).is_file()


def prepare_all(store, documents, *, demo=False):
    """Use loaded drafts where available and reject invalid or overlapping targets."""
    if demo:
        return prepare_demos(store, documents)
    jobs, views, errors, skipped = [], {}, [], []
    for game in GAMES:
        try:
            document = documents.get(game) or store.open_game(game)
            view = document.validate()
            views[game] = view
            if game == 'anno1404':
                reason = 'missing_saves' if not any(path.is_dir() for path in view.saves()) else None
            else:
                reason = None if has_game_installation(view) else 'missing_installation'
                if reason is None and not any(view.path(key) and view.path(key).is_dir() for key in ('account', 'stamps')):
                    reason = 'missing_inputs'
            if reason:
                skipped.append(dict(game=game, reason=reason))
                continue
            actions = ('analyze',) if game == 'anno1404' else ('analyze', 'stamps')
            for action in actions:
                if game != 'anno1404':
                    source = view.path('account' if action == 'analyze' else 'stamps')
                    if source is None or not source.is_dir():
                        skipped.append(dict(game=game, action=action,
                                            reason='missing_saves' if action == 'analyze' else 'missing_stamps'))
                        continue
                view.validate(action)
                jobs.append(GalleryJob(game, action, document))
        except Exception as exc:
            errors.append(game + ': ' + str(exc))
    active = {job.game for job in jobs}
    for game, view in views.items():
        if game not in active:
            continue
        targets = [view.report_output, view.log_output, view.work_output]
        if game != 'anno1404':
            targets.append(view.stamp_output)
        for other, other_view in views.items():
            if game == other:
                continue
            other_targets = [other_view.report_output, other_view.log_output, other_view.work_output]
            if other != 'anno1404':
                other_targets.append(other_view.stamp_output)
            if other not in active:
                other_targets = []
            for target in targets:
                if any(target.is_relative_to(path) or path.is_relative_to(target)
                       for path in [*other_targets, *other_view.all_sources()]):
                    errors.append(f'{game} / {other}: overlapping paths: {target}')
    if errors:
        raise BatchError('\n'.join(dict.fromkeys(errors)))
    return GalleryPlan(tuple(jobs), tuple(skipped))


def prepare_demos(store, documents):
    """Queue only the standard demo workers and check their isolated destinations."""
    jobs, skipped, errors, outputs, protected = [], [], [], {}, set()
    for game in GAMES:
        try:
            document = documents.get(game) or store.open_game(game, create=False)
            view = document.validate()
            protected.update(canonical(path) for path in (view.report_output, view.stamp_output, *view.all_sources()))
            if game != 'anno1404' and not has_game_installation(view):
                skipped.append(dict(game=game, reason='missing_installation'))
                continue
            plan = prepare_execution(view, ROOT / game, 'demo')
            outputs[game] = {canonical(path) for path in output_paths(plan.settings, plan.tasks)}
            jobs.append(GalleryJob(game, 'demo', document))
        except (OSError, ValueError, KeyError) as exc:
            errors.append(game + ': ' + str(exc))

    for game, targets in outputs.items():
        other_outputs = {path for other, paths in outputs.items() if game != other for path in paths}
        for target in sorted(targets):
            if any(overlaps(target, path) for path in protected | other_outputs):
                errors.append(f'{game}: overlapping demo output: {target}')
    if errors:
        raise BatchError('\n'.join(dict.fromkeys(errors)))
    return GalleryPlan(tuple(jobs), tuple(skipped))
