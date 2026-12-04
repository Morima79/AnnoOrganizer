"""Group save histories by map options, folder scope and optional saved geometry."""
from collections import defaultdict


MAP_OPTIONS = {
    'anno117': ('SetupMapTemplateType', 'SetupStartSession', 'SetupStartSessionIslandSize',
                'SetupStartSessionIslandDifficulty', 'SetupFertility', 'SetupRawMaterial',
                'SetupStartForestSize', 'DefaultStartProvince'),
    'anno1800': ('SetupMapType', 'SetupStartSession', 'SetupStartSessionIslandSize',
                 'SetupStartSessionIslandDifficulty', 'SetupFertility', 'SetupRawMaterial'),
}
MODE_OPTIONS = ('EnableScenario', 'EnableCampaign', 'CreativeMode')


def setup_values(setup):
    """Normalise dictionary and FileDB path-list representations, keeping list order."""
    if isinstance(setup, dict):
        return {key: tuple(values) for key, values in setup.items()}
    values = defaultdict(list)
    for path, value in setup:
        if path[-1] != 'count':
            values[path[0]].append(value)
    return {key: tuple(items) for key, items in values.items()}


def latest_known_values(setups):
    """Use newest values first and fill missing fields from older saves."""
    values = {}
    for setup in setups:
        for key, value in setup_values(setup).items():
            if value:
                values.setdefault(key, value)
    return values


def map_variant_identity(game, seed, values, campaign=''):
    """Identify a displayed map independently of save files and catalogue order."""
    options = tuple((key, values[key]) for key in MAP_OPTIONS[game] if key in values)
    mode = next((key for key in MODE_OPTIONS if any(values.get(key, (0,)))), 'sandbox')
    scenario = values.get('Maps', ()) if game == 'anno1800' and mode == 'EnableScenario' else ()
    return seed, mode, options, scenario, str(campaign) if not options else ''


def conflicting_geometries(layouts):
    """Detect regional disagreements in one pass without comparing every pair."""
    known = {}
    for layout in layouts:
        for region, fingerprint in layout.items():
            if region in known and known[region] != fingerprint:
                return True
            known[region] = fingerprint
    return False


def campaign_variants(game, entries):
    """Keep campaign options stable while splitting conflicting saved layouts.

    Entries contain seed, campaign, order, setup and item, plus an optional scope.
    Histories and variants never cross scope boundaries. Latest known menu values
    define the campaign's map options; older saves fill missing values. DLC lists,
    internal paths, participants and patch-added flags do not define map identity.
    Supplied geometry can distinguish layouts even inside one campaign history.
    Unknown map options remain unknown rather than being guessed as defaults.
    """
    histories = defaultdict(list)
    for entry in entries:
        histories[entry['seed'], entry['campaign'], entry.get('scope', '')].append(entry)
    groups = defaultdict(list)
    geometric = defaultdict(list)
    for (seed, campaign, scope), history in histories.items():
        ordered = sorted(history, key=lambda entry: entry['order'], reverse=True)
        values = latest_known_values(entry['setup'] for entry in ordered)
        key = map_variant_identity(game, seed, values, campaign) + (scope,)
        items = [entry['item'] for entry in history]
        if game == 'anno1800' and 'geometry' in ordered[0]:
            for entry in history:
                geometric[key].append((entry['geometry'], str(campaign), [entry['item']]))
        else:
            groups[key].extend(items)
    for key, campaigns in geometric.items():
        layouts = {}
        for geometry, campaign, items in campaigns:
            identity = ('known', tuple(sorted(geometry.items()))) if geometry else ('unknown', campaign)
            if identity not in layouts:
                layouts[identity] = dict(geometry=geometry, campaign=campaign, items=[])
            layouts[identity]['items'].extend(items)
        known = [layout['geometry'] for layout in layouts.values() if layout['geometry']]
        def conflicts(left, right):
            return any(left[r] != right[r] for r in left.keys() & right.keys())
        def compatible(left, right):
            return bool(left.keys() & right.keys()) and not conflicts(left, right)
        variants = []
        for layout in sorted(layouts.values(), key=lambda c: (-len(c['geometry']), repr(sorted(c['geometry'].items())), c['campaign'])):
            geometry, campaign, items = layout['geometry'], layout['campaign'], layout['items']
            alternatives = [other for other in known if compatible(geometry, other)]
            ambiguous = conflicting_geometries(alternatives)
            matches = [v for v in variants if not v['isolated'] and compatible(geometry, v['geometry'])]
            ambiguous = ambiguous or conflicting_geometries(v['geometry'] for v in matches)
            if matches and not ambiguous:
                target = matches[0]
                target['geometry'].update(geometry)
                target['items'].extend(items)
                for other in matches[1:]:
                    target['geometry'].update(other['geometry'])
                    target['items'].extend(other['items'])
                    variants.remove(other)
            else:
                # Missing or ambiguous geometry cannot prove equality to another campaign.
                variants.append(dict(geometry=dict(geometry), campaign=campaign, items=list(items), isolated=ambiguous or not geometry))
        for variant in variants:
            identity = tuple(sorted(variant['geometry'].items())) or ('unknown', variant['campaign'])
            groups[key + (identity,)].extend(variant['items'])
    return [(key[0], items) for key, items in sorted(groups.items(), key=lambda pair: (pair[0][0], repr(pair[0][1:])))]
