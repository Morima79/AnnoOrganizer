"""Share stamp-worker paths and cleanup of registered generated images."""
from collections import namedtuple
from pathlib import Path

from shared.anno_execution import checkpoint


StampPaths = namedtuple('StampPaths', 'root game library output cache')


def stamp_paths(settings, game):
    """Validate game identity before exposing paths to an exporter."""
    if game not in ('anno117', 'anno1800') or settings.game != game:
        raise ValueError('Die Einstellungsdatei gehört nicht zu ' + game + '.')
    checkpoint()
    settings.validate('stamps')
    return StampPaths(settings.output, settings.path('game_data'), settings.path('stamps'),
                      settings.stamp_output / 'library', settings.stamp_cache)


def remove_obsolete(previous, current, directory):
    """Remove only registered PNGs/thumbnails inside the generated library."""
    directory = Path(directory).resolve()
    live = {(directory.parent / row[key]).resolve()
            for row in current for key in ('png', 'thumb')}
    old = {(directory.parent / row[key]).resolve()
           for row in previous for key in ('png', 'thumb')}
    count = 0
    for source in old - live:
        if (not source.is_relative_to(directory) or source.suffix.lower() not in ('.png', '.jpg')
                or any(part.lower() == 'backups' for part in source.relative_to(directory).parts)
                or not source.is_file()):
            continue
        source.unlink()
        count += 1
    return count
