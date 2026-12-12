"""Batocera 43's configgen generator for the native Linux build of Xenia Edge.

Batocera 43's own Xenia support runs the Windows builds under Wine. This runs
xenia_edge natively with Vulkan, as the "xenia-edge" emulator of the xbox360
system. emulatorlauncher-edge registers it, so Batocera's launcher still sets
up controllers, hotkeys, the power mode and the video mode around it. Batocera
44 replaced configgen; xenia_edge_emulator.py is this for it. Both build the
command line with xenia_edge_options.py.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

from configgen import Command
from configgen.batoceraPaths import configure_emulator
from configgen.controller import generate_sdl_game_controller_config
from configgen.generators.Generator import Generator

import xenia_edge_options

if TYPE_CHECKING:
    from configgen.types import HotkeysContext


class XeniaEdgeGenerator(Generator):

    def getHotkeysContext(self) -> HotkeysContext:
        return {
            "name": "xenia-edge",
            "keys": {"exit": ["KEY_LEFTALT", "KEY_F4"]},
        }

    def getMouseMode(self, config, rom):
        return True

    def getInGameRatio(self, config, gameResolution, rom):
        return 16 / 9

    def executionDirectory(self, config, rom):
        return xenia_edge_options.XENIA_EDGE_DIR

    def generate(self, system, rom, playersControllers, metadata, guns, wheels, gameResolution):
        display = None
        if gameResolution:
            display = (int(gameResolution['width']), int(gameResolution['height']))
        command, env = xenia_edge_options.command(
            system.config, rom, configure_emulator(rom), display)
        env['SDL_GAMECONTROLLERCONFIG'] = generate_sdl_game_controller_config(playersControllers)
        return Command.Command(array=command, env=env)
