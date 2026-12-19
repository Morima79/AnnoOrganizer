"""Discover modern Anno saves in account folders and optional archives."""


def account_and_archive_saves(account, archive, extension):
    """Yield each file with its source root and label, preferring the account on overlap."""
    for root, source in ((account, 'Spielkonto'), (archive, 'Archiv')):
        if root is None or (source == 'Archiv' and root.is_relative_to(account)):
            continue
        for path in sorted(root.rglob('*' + extension)):
            if path.name.lower().startswith('accountdata') or not path.is_file():
                continue
            if source != 'Archiv' or not path.is_relative_to(account):
                yield root, source, path
