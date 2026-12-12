"""Batocera 44's emulator class for the native Linux build of this Xenia Edge.

Batocera 44 ships has207's upstream Xenia Edge as its own "xenia-edge"
emulator (in /usr/bin/xenia-edge). emulatorlauncher-edge has batocera-launch
use this class for that name instead, so the xbox360 system runs this fork's
build from /userdata, while Batocera still sets up controllers, hotkeys, the
power mode, the video mode, the HUD and the bezel around it. The command line
comes from xenia_edge_options.py, shared with Batocera 43's
xeniaEdgeGenerator.py.

Unlike Batocera's own class, this doesn't rewrite xenia-edge.config.toml at each
launch: options set in EmulationStation go on the command line for that run, and
unset ones leave the file, as tuned there, in charge.
"""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from batocera_common.dataclasses import cached_dataclass, cached_property
from batocera_common.vulkan import get_vulkan_info
from batocera_launch import BatoceraException, Command, Emulator
from batocera_launch.paths import configure_emulator

import xenia_edge_options

if TYPE_CHECKING:
    from pathlib import Path

    from batocera_launch.types import HotkeysContext


@cached_dataclass
class XeniaEdge(Emulator):
    needs_sdl_game_controller_config = True

    @cached_property
    def hotkeygen_context(self) -> HotkeysContext:
        return {
            'name': 'xenia-edge',
            'keys': {'exit': ['KEY_LEFTALT', 'KEY_F4']},
        }

    @property
    def execution_path(self) -> Path:
        return xenia_edge_options.XENIA_EDGE_DIR

    @property
    def needs_mouse(self) -> bool:
        return True

    @cached_property
    def in_game_ratio(self) -> float:
        return 16 / 9 if xenia_edge_options.widescreen(self.config) else 4 / 3

    async def configure(self) -> Command:
        if not await get_vulkan_info():
            raise BatoceraException('xenia-edge needs a Vulkan driver, and this system has none')

        display = None
        if self.resolution is not None:
            display = (self.resolution.width, self.resolution.height)
        # Reads the game's title ID and rewrites the patch menus: file work, kept
        # off the event loop that is setting up the rest of the launch.
        args, env = await asyncio.to_thread(
            xenia_edge_options.command, self.config, self.rom, configure_emulator(self.rom), display
        )
        # As Batocera does for its SDL emulators: the controllers through evdev,
        # so the mappings set up in EmulationStation apply.
        env['SDL_JOYSTICK_HIDAPI'] = '0'
        return Command(args, env=env)
