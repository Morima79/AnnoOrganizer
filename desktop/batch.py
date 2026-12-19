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
    outputs = {}
    sources = {}
    for game, view in views.items():
        actions = {job.action for job in jobs if job.game == game}
        try:
            sources[game] = {canonical(path) for path in view.all_sources()}
            if actions:
                paths = output_paths(view, actions, include_container=False)
                outputs[game] = (canonical(view.output), {canonical(path) for path in paths})
        except (OSError, ValueError, KeyError) as exc:
            errors.append(game + ': ' + str(exc))
    for game, (container, targets) in outputs.items():
        for other, other_sources in sources.items():
            if game == other:
                continue
            other_container, other_targets = outputs.get(other, (None, set()))
            if other_container is not None:
                other_targets = other_targets | {other_container}
            for target in sorted(targets | {container}):
                # A root container may contain separate inputs outside its actual write paths.
                source_conflict = any(target.is_relative_to(path) or
                                      (target in targets and path.is_relative_to(target)) for path in other_sources)
                if source_conflict or any(overlaps(target, path) for path in other_targets):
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
