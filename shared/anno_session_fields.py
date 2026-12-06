"""Project saved island identities and object anchors in one session traversal."""
from shared.anno_file_formats import fields


class SessionFields:
    """Keep only the leaves shared by island names, positions and service markers."""

    def __init__(self, data):
        self.rows = []
        markers = set()
        keep = {'AreaInfo', 'guid', 'Position', 'ParticipantID',
                'Warehouse', 'Residence7', 'Factory7', 'BuildingModule'}
        for path, raw in fields(data, keep=keep, prefix=('GameSessionManager',)):
            if path[:2] == ('GameSessionManager', 'AreaInfo'):
                self.rows.append((path, raw))
            elif len(path) >= 8 and path[3:7] == ('AreaObjectManager', 'GameObject', 'objects', '[]'):
                tail = path[7:]
                if tail == ('guid',):
                    markers.clear()
                if tail in (('guid',), ('Position',), ('ParticipantID', 'id')):
                    self.rows.append((path, raw))
                elif tail[0] in ('Warehouse', 'Residence7', 'Factory7', 'BuildingModule') and tail[0] not in markers:
                    # Marker consumers need presence, not every building property.
                    markers.add(tail[0])
                    self.rows.append((path, raw))

    def reader(self, data, *, prefix=None, containers=False):
        """Expose the original leaf order without decoding the session again."""
        return ((path, raw) for path, raw in self.rows
                if prefix is None or path[:len(prefix)] == prefix)
