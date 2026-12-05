"""Render setting-specific game texts without translating raw values or identities."""
from collections import defaultdict
from functools import lru_cache
from html import escape
import json
from pathlib import Path


@lru_cache(maxsize=1)
def resources():
    folder = Path(__file__).resolve().parents[1] / 'templates'
    catalog = json.loads((folder / 'game_settings.json').read_text(encoding='utf-8'))
    messages = json.loads((folder / 'locales/de.json').read_text(encoding='utf-8'))
    return catalog['games'], messages


def binding(key):
    return f'<span data-i18n="{escape(key, quote=True)}">{escape(resources()[1][key])}</span>'


def known(game, key):
    return key in resources()[0][game]


def name(game, key, fallback=None, html=False):
    entry = resources()[0][game].get(key)
    if entry:
        return binding(entry['label']) if html else resources()[1][entry['label']]
    raw = fallback or key
    return '<span data-i18n-ignore>' + escape(raw) + '</span>' if html else raw


def value(game, key, values, html=False):
    entry = resources()[0][game].get(key, {})
    result = []
    for raw in values:
        text = str(raw)
        digits = text.removeprefix('-')
        if (entry.get('value_type') == 'text' or
                entry.get('value_type') == 'integer' and digits.isascii() and digits.isdigit()):
            result.append('<span data-i18n-ignore>' + escape(text) + '</span>' if html else text)
            continue
        translation = entry.get('values', {}).get(text)
        if translation:
            result.append(binding(translation['key']) if html else resources()[1][translation['key']])
        else:
            text = str(raw)
            result.append(('<code data-i18n-ignore>' + escape(text) + '</code> (' + binding('setting.unknownValue') + ')')
                          if html else text + ' (' + resources()[1]['setting.unknownValue'] + ')')
    if not result:
        return binding('stats.unavailable') if html else resources()[1]['stats.unavailable']
    return ', '.join(result)


def row(game, key, values, fallback=None):
    return '<div><dt>' + name(game, key, fallback, html=True) + '</dt><dd>' + value(game, key, values, html=True) + '</dd></div>'


def description(game, pairs):
    return ' · '.join(name(game, key, html=True) + ': ' + value(game, key, values, html=True)
                      for key, values in pairs)


def applicable_1404_settings(settings, mode):
    """Limit setup labels to modes where the saved parameters describe the menu."""
    if str(mode) == '4':
        return {'MissionDifficulty': settings['MissionDifficulty']} if 'MissionDifficulty' in settings else {}
    if str(mode) != '0':
        # Scenario scripts can replace setup defaults with per-player state.
        return {}
    internal = {'RandomMap', 'MissionDifficulty', 'EnableTraderQuests',
                'InitialPeaceTreaty', 'StartWithWarehouse', 'StartShips'}
    return {key: raw for key, raw in settings.items() if key not in internal}


# Menu order is verified from installed setup scenes and the 1404 menu inspection.
# Supplemental metadata follows the menu groups; it does not imply a menu option.
SETUP_GROUPS = {
    'anno1800': (
        ('world', ('SelectedDifficultyPreset', 'GameSeed', 'SetupStartSession',
                   'SetupStartSessionIslandSize', 'SetupStartSessionIslandDifficulty',
                   'SetupFertility', 'SetupRawMaterial', 'SetupMapType')),
        ('characters', ('SecondParties',)),
        ('factions', ('ThirdParties',)),
        ('features', ('SetupRevenue', 'SetupInactiveCosts', 'SetupConstructionCostRefund',
                      'SetupRelocateBuildings', 'SetupTraderRefillRate', 'SetupIncidents',
                      'SetupOptionalQuestFrequency', 'SetupInfluence', 'SetupSkyscraperMaintenance')),
        ('start', ('SetupStartShips', 'SetupStartWithKontor', 'SetupStartCredits', 'SetupRevealedMap')),
        ('victory', ('SetupVictoryConditionAllOrOne', 'SetupVictoryConditionMonuments',
                     'SetupVictoryConditionInvestors', 'SetupVictoryConditionPopulation',
                     'SetupVictoryConditionWealth', 'SetupVictoryConditionIncome', 'SetupVictoryConditionDiplomacy')),
        ('general', ('GameSetupDifficulty', 'EnableCampaign', 'EnableScenario', 'CreativeMode',
                     'Customizable', 'ActiveDLCs', 'ActiveMods', 'ActiveLocalMods', 'Maps')),
        ('additional', ()),
    ),
    'anno117': (
        ('balance', ('SetupNeedConsumption', 'SetupSettlementCost', 'SetupTaxes', 'SetupMaintenance',
                     'SetupInactiveCosts', 'SetupConstructionCostRefund', 'SetupRelocateBuildings',
                     'SetupIncidents', 'SetupIncidentPrevention', 'SetupNegativeCityStatusAttributes',
                     'SetupResearchSpeed', 'SetupTraderRefillRate', 'SetupTraderPassiveTradeStock',
                     'SetupTraderPassiveTradeBudget', 'SetupTraderTraderPrices', 'SetupContractCooldown',
                     'SetupMoneyBailout', 'SetupIncludeShipsForAnnihilation', 'SetupMetaInventoryAccess',
                     'SetupContinetnalIslandSettlementCosts', 'SetupContinentalIslandAllowRivalSettling')),
        ('start', ('SetupStartShips', 'SetupStartWithKontor', 'SetupStartGoods',
                   'SetupStartCredits', 'SetupDistributionWorkforce', 'SetupRevealedMap',
                   'SetupContinentalIslandStart')),
        ('world', ('SetupMapTemplateType', 'SetupStartSessionIslandSize', 'SetupFertility',
                   'SetupStartForestSize', 'SetupRawMaterial', 'GameSeed', 'SetupVolcanoEruptionActive',
                   'SetupVolcanoIncidents', 'SetupVolcanoObsidianDrops')),
        ('content', ()),
        ('emperor', ('SetupStartEmperor',)),
        ('dlcs', ('ActiveDLCs',)),
        ('characters', ('DefaultSecondParties',)),
        ('general', ('EnableCampaign', 'EnableScenario', 'CreativeMode', 'DefaultStartProvince',
                     'ActiveMods', 'ActiveLocalMods')),
        ('additional', ('GeneratedWorldSize', 'GeneratedIslandSize', 'SetupStartSession',
                        'SetupStartSessionIslandDifficulty', 'MapDimensions')),
    ),
    'anno1404': (
        ('general', ('Difficulty', 'MissionDifficulty')),
        ('players', ('Participants', 'CorsairStrength', 'InitialTreaty')),
        ('world', ('WorldSize', 'MapDimensions', 'IslandSize', 'Fertilities',
                   'IslandDifficulty', 'Resources', 'NeutralBuildingAmount')),
        ('features', ('DemolitionReturn', 'QuestFrequency', 'Disasters')),
        ('start', ('StartSituation', 'StartHonour', 'StartCredit', 'StartItems',
                   'DiscoveredMap', 'Espionage', 'TownAcquisition')),
        ('victory', ('VictoryGold', 'VictoryPopulation', 'VictoryQuests', 'VictoryMonument',
                     'VictoryDiplomacy', 'VictoryShips', 'VictoryEnvoys', 'VictoryNoblemen',
                     'VictoryAchievements', 'VictoryMetropolisQuests',
                     'VictoryEmperorQuests', 'VictorySultanQuests')),
        ('additional', ()),
    ),
}


def grouped_rows(game, rows):
    """Group pre-rendered leaves by game menu without interpreting their values."""
    groups = defaultdict(list)
    definitions = SETUP_GROUPS[game]
    for key, row in rows:
        # Anno 117 exposes no configurable victory conditions in its setup menu.
        if game == 'anno117' and key.startswith('SetupVictoryCondition'):
            continue
        group = next((group for group, keys in definitions if key in keys), 'additional')
        groups[group].append((key, row))
    return '<div class="setup-groups">' + ''.join(
        '<section class="setup-group"><h4>' + binding('setting.' + game + 'Group.' + group)
        + '</h4><dl>' + ''.join(row for _, row in sorted(groups[group],
            key=lambda item: keys.index(item[0]) if item[0] in keys else len(keys))) + '</dl></section>'
        for group, keys in definitions if groups[group]) + '</div>'
