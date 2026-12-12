"""Writes xenia-edge's advanced game options for EmulationStation.

es_features_xenia-edge.cfg, beside this, has every option this build offers.
Batocera 44 and later ship a menu of their own for "xenia-edge" (their
upstream build), and EmulationStation shows every es_features file's options
for an emulator together, adding rather than replacing one of the same name, so
the options that menu already has would show twice. This writes the options to
EmulationStation's folder less the ones Batocera's menu has; their names are
the same, so Batocera's entries set this build too.

The install runs it as a script, and the launcher again at each launch, so a
Batocera update that changes its menu is followed once EmulationStation
restarts.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path
from xml.etree import ElementTree

ES_FEATURES = Path('/userdata/system/configs/emulationstation/es_features_xenia-edge.cfg')
# Every option this build offers.
ES_FEATURES_BASE = Path(__file__).resolve().parent / 'es_features_xenia-edge.cfg'
# Batocera's own menus, which have xenia-edge's since Batocera 44.
STOCK_FEATURES = Path('/usr/share/emulationstation/es_features.cfg')


def stock_options(stock: Path = STOCK_FEATURES) -> set[str]:
    """The options (feature and shared feature values) of Batocera's own menu
    for xenia-edge."""
    try:
        root = ElementTree.parse(stock).getroot()
    except (OSError, ElementTree.ParseError):
        return set()
    options = set()
    for emulator in root.iter('emulator'):
        names = {name.strip() for name in emulator.get('name', '').split(',')}
        if 'xenia-edge' not in names:
            continue
        for element in emulator:
            if element.tag in ('feature', 'sharedFeature') and element.get('value'):
                options.add(element.get('value'))
    return options


def base_menu(base: Path = ES_FEATURES_BASE, stock: Path = STOCK_FEATURES) -> str:
    """This build's options, less any Batocera's own menu for xenia-edge has."""
    text = base.read_text(encoding='utf-8')
    have = stock_options(stock)
    if not have:
        return text
    root = ElementTree.fromstring(text)
    for emulator in root.iter('emulator'):
        for element in list(emulator):
            if element.get('value') in have:
                emulator.remove(element)
    ElementTree.indent(root, '  ')
    return ('<?xml version="1.0" encoding="UTF-8" ?>\n'
            '<!-- Written by xenia_edge_menu.py from es_features_xenia-edge.cfg in\n'
            '     /userdata/system/xenia-edge: the options for this Xenia Edge build\n'
            '     that Batocera\'s own menu for xenia-edge lacks. -->\n'
            + ElementTree.tostring(root, encoding='unicode') + '\n')


def write_menu(extra: str = '', base: Path = ES_FEATURES_BASE, out: Path = ES_FEATURES,
               stock: Path = STOCK_FEATURES) -> bool:
    """Writes the options, with extra (more <feature> lines) added at the end.
    True if the file changed, which EmulationStation picks up when it next
    starts."""
    text = base_menu(base, stock)
    end = text.rindex('  </emulator>')
    text = text[:end] + extra + text[end:]
    try:
        if out.read_text(encoding='utf-8') == text:
            return False
    except OSError:
        pass
    out.parent.mkdir(parents=True, exist_ok=True)
    temporary = out.with_name(out.name + '.tmp')
    temporary.write_text(text, encoding='utf-8')
    os.replace(temporary, out)
    return True


if __name__ == '__main__':
    # The install writes it into a test prefix through these.
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ES_FEATURES
    changed = write_menu(out=out)
    print(f'{out}: {"written" if changed else "unchanged"}')
    sys.exit(0)
