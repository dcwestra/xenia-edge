"""Xenia Edge's command line on Batocera, from EmulationStation's options.

Shared by the two launchers: xenia_edge_emulator.py for Batocera 44 and later
(batocera_launch) and xeniaEdgeGenerator.py for Batocera 43 (configgen). Only
plain Python here, so it loads under either.

Layout under /userdata, all of it persistent across Batocera updates:
  system/xenia-edge/xenia_edge       the emulator
  system/configs/xenia-edge/         storage root: xenia-edge.config.toml,
                                     config/<title id>.config.toml, patches/
  system/cache/xenia-edge/           shader and pipeline caches
  saves/xbox360/                     content (profiles, saves), shared with
                                     the Wine builds
  system/logs/xenia-edge/<game>.log  the last session of each game

The option names are Batocera's own, from the menu it ships for its upstream
Xenia Edge build since Batocera 44 (EmulationStation shows that menu and
es_features_xenia-edge.cfg's together, as one), so its menu sets this build
too. Before that, this build's menu used Xenia Canary's names where they meant
the same; those still count when the new name isn't set, so settings made then
keep working.
"""

from __future__ import annotations

import logging
import tomllib
from pathlib import Path
from typing import Any, Protocol

import xenia_edge_menu

_logger = logging.getLogger(__name__)

USERDATA = Path('/userdata')
XENIA_EDGE_DIR = USERDATA / 'system' / 'xenia-edge'
XENIA_EDGE_BIN = XENIA_EDGE_DIR / 'xenia_edge'
XENIA_EDGE_STORAGE = USERDATA / 'system' / 'configs' / 'xenia-edge'
XENIA_EDGE_CACHE = USERDATA / 'system' / 'cache' / 'xenia-edge'
XENIA_EDGE_CONTENT = USERDATA / 'saves' / 'xbox360'
XENIA_EDGE_LOGS = USERDATA / 'system' / 'logs' / 'xenia-edge'

# internal_display_resolution's custom size, set by internal_display_resolution_x
# and _y, whose ranges end here.
_CUSTOM_RESOLUTION = 17
_MAX_CUSTOM_RESOLUTION = (1920, 1080)


class Config(Protocol):
    """What both Batocera launchers' game settings offer."""

    def __contains__(self, key: object, /) -> bool: ...
    def get_bool(self, key: str, default: bool = False, /) -> bool: ...
    def get_int(self, key: str, default: Any = None, /) -> Any: ...
    def get_str(self, key: str, default: Any = None, /) -> Any: ...


def _flag(value: bool) -> str:
    return 'true' if value else 'false'


# Options that go on the command line only when set: (option, its name before
# Batocera 44 or None, Xenia Edge cvar, type). Unset ones leave
# xenia-edge.config.toml in charge, and a game's own config/<title id>.config.toml
# still wins over any of them, as it does over any command line setting.
_OPTIONS: tuple[tuple[str, str | None, str, type], ...] = (
    ('xenia_edge_resolution', 'xenia_resolution', 'internal_display_resolution', int),
    ('xenia_edge_postprocess_scaling_and_sharpening', 'xenia_edge_scaling',
     'postprocess_scaling_and_sharpening', str),
    ('xenia_edge_postprocess_antialiasing', 'xenia_edge_antialiasing',
     'postprocess_antialiasing', str),
    ('xenia_edge_postprocess_ffx_cas_additional_sharpness', None,
     'postprocess_ffx_cas_additional_sharpness', float),
    ('xenia_edge_postprocess_ffx_fsr_sharpness_reduction', None,
     'postprocess_ffx_fsr_sharpness_reduction', float),
    ('xenia_edge_vsync_fps', 'xenia_vsync_fps', 'framerate_limit', int),
    ('xenia_edge_widescreen', None, 'widescreen', bool),
    ('xenia_edge_async_shader_compilation', None, 'async_shader_compilation', bool),
    ('xenia_edge_render_target_path', None, 'render_target_path', str),
    ('xenia_edge_occlusion_query', None, 'occlusion_query', str),
    ('xenia_edge_precise_interpolation', None, 'precise_interpolation', bool),
    ('xenia_edge_disable_context_promotion', None, 'disable_context_promotion', bool),
    ('xenia_page_state', None, 'clear_memory_page_state', bool),
    ('xenia_edge_limit_hard', 'xenia_limit_hard', 'texture_cache_memory_limit_hard', int),
    ('xenia_edge_limit_render_to_texture', 'xenia_limit_render_to_texture',
     'texture_cache_memory_limit_render_to_texture', int),
    ('xenia_edge_limit_soft', 'xenia_limit_soft', 'texture_cache_memory_limit_soft', int),
    ('xenia_edge_limit_soft_lifetime', 'xenia_limit_soft_lifetime',
     'texture_cache_memory_limit_soft_lifetime', int),
    ('xenia_edge_vibration', None, 'vibration', bool),
    ('xenia_edge_deadzone_left', None, 'left_stick_deadzone_percentage', float),
    ('xenia_edge_deadzone_right', None, 'right_stick_deadzone_percentage', float),
    ('xenia_edge_achievement', 'xenia_achievement', 'show_achievement_notification', bool),
    ('xenia_edge_mangohud', None, 'use_mangohud', bool),
    ('xenia_edge_kinect', None, 'allow_nui_initialization', bool),
    ('xenia_edge_avatars', None, 'allow_avatar_initialization', bool),
)
# Not passed on: xenia_edge_apu, as the only Linux audio backend is SDL (its
# "alsa" isn't one, and Xenia falls back to SDL for it); xenia_edge_cache, as
# Xenia has no mount_cache option any more; and xenia_readback_resolve, Batocera's
# Wine Xenia's option, which for those builds is D3D12's optional, costly
# readback, often turned off per game for speed, while here readback_resolve is
# how GPU output reaches the CPU at all - off, a game that reads it back, such
# as Fable II for its texture morphs, gets nothing.


def _option(config: Config, option: str, legacy: str | None) -> str | None:
    """Which of the option's names is set, if either."""
    if option in config:
        return option
    if legacy is not None and legacy in config:
        return legacy
    return None


def _get_bool(config: Config, option: str, legacy: str | None, default: bool) -> bool:
    name = _option(config, option, legacy)
    return default if name is None else config.get_bool(name)


def _get_int(config: Config, option: str, legacy: str | None, default: int) -> int:
    name = _option(config, option, legacy)
    return default if name is None else config.get_int(name, default)


def resolve_playlist(rom: Path) -> Path:
    # A .xbox360 file names a disc installation or XBLA title, relative to the
    # file, on its first line - as with Batocera's Wine Xenia.
    if rom.suffix != '.xbox360':
        return rom
    with rom.open() as playlist:
        first_line = playlist.readline().strip().lstrip('/')
    target = rom.parent / first_line
    if target.exists():
        return target
    _logger.error('%s names %s, which does not exist', rom, target)
    return rom


def xenia_setting(section: str, name: str, default: Any) -> Any:
    """A setting from xenia-edge.config.toml, as Xenia Edge itself has it."""
    try:
        with (XENIA_EDGE_STORAGE / 'xenia-edge.config.toml').open('rb') as settings:
            return tomllib.load(settings).get(section, {}).get(name, default)
    except (OSError, tomllib.TOMLDecodeError):
        return default


def widescreen(config: Config) -> bool:
    return _get_bool(config, 'xenia_edge_widescreen', None,
                     xenia_setting('Console', 'widescreen', True))


def raise_max_map_count(minimum: int = 1048576) -> None:
    # Xenia maps guest memory and its write watches in many small ranges, and
    # demanding titles exhaust the kernel's default of 65530 mappings, after
    # which memory protection fails mid-game. The launcher runs as root, and the
    # setting only lasts until reboot. SteamOS ships a higher value still.
    path = Path('/proc/sys/vm/max_map_count')
    try:
        if int(path.read_text()) < minimum:
            path.write_text(str(minimum))
            _logger.debug('Raised vm.max_map_count to %d', minimum)
    except (OSError, ValueError) as e:
        _logger.warning('Could not raise vm.max_map_count: %s', e)


def settings(config: Config, display: tuple[int, int] | None) -> list[str]:
    """The command line settings the game's options ask for. display is the
    screen's size, for the Display Resolution choice of the internal resolution."""
    args = [
        f'--fullscreen={_flag(config.get_bool("xenia_fullscreen", True))}',
        f'--apply_patches={_flag(_get_bool(config, "xenia_edge_patches", "xenia_patches", True))}',
        f'--license_mask={_get_int(config, "xenia_edge_license", "xenia_license", 1)}',
        f'--user_language={_get_int(config, "xenia_edge_language", "xenia_language", 1)}',
        f'--user_country={_get_int(config, "xenia_edge_country", "xenia_country", 103)}',
    ]
    for option, legacy, cvar, kind in _OPTIONS:
        name = _option(config, option, legacy)
        if name is None:
            continue
        if kind is bool:
            value = _flag(config.get_bool(name))
        elif kind is int:
            value = str(config.get_int(name, 0))
        elif kind is float:
            try:
                value = repr(float(config.get_str(name, '')))
            except ValueError:
                _logger.warning('Ignoring %s=%r, not a number', name, config.get_str(name, ''))
                continue
        else:
            value = config.get_str(name, '')
        args.append(f'--{cvar}={value}')

    if (_get_int(config, 'xenia_edge_resolution', 'xenia_resolution', 0) == _CUSTOM_RESOLUTION
            and display is not None):
        # "Display Resolution": the screen's own size, as far as Xenia allows.
        width = min(display[0], _MAX_CUSTOM_RESOLUTION[0])
        height = min(display[1], _MAX_CUSTOM_RESOLUTION[1])
        args += [f'--internal_display_resolution_x={width}',
                 f'--internal_display_resolution_y={height}']
    if 'xenia_edge_resolution_scale' in config:
        scale = config.get_int('xenia_edge_resolution_scale', 1)
        args += [f'--draw_resolution_scale_x={scale}', f'--draw_resolution_scale_y={scale}']
    if 'xenia_edge_vsync' in config:
        # With VSync off, frames are presented at once, tearing if they must.
        args.append('--vulkan_allow_present_mode_immediate='
                    + _flag(not config.get_bool('xenia_edge_vsync')))
    if 'xenia_edge_guest_refresh_rate' in config:
        rate = config.get_str('xenia_edge_guest_refresh_rate', '60hz')
        args += [f'--use_50Hz_mode={_flag(rate == "50hz")}',
                 f'--guest_display_refresh_cap={_flag(rate != "uncapped")}']
    return args


def command(config: Config, rom: Path, configure: bool,
            display: tuple[int, int] | None) -> tuple[list[str | Path], dict[str, str]]:
    """Xenia Edge's command line and environment, apart from the controllers'
    SDL mappings, which each launcher adds its own way. configure is True for
    Batocera's "configure the emulator" launch, with no game."""
    for directory in (XENIA_EDGE_STORAGE, XENIA_EDGE_CACHE, XENIA_EDGE_CONTENT, XENIA_EDGE_LOGS):
        directory.mkdir(parents=True, exist_ok=True)
    raise_max_map_count()

    # One log per game, so playing another doesn't replace the last session of
    # the one that had a problem.
    log_file = XENIA_EDGE_LOGS / f'{"config" if configure else rom.stem}.log'
    # Settings go on the command line, overriding xenia-edge.config.toml for this
    # run without rewriting what the user tuned in it.
    args: list[str | Path] = [
        XENIA_EDGE_BIN,
        f'--storage_root={XENIA_EDGE_STORAGE}',
        f'--content_root={XENIA_EDGE_CONTENT}',
        f'--cache_root={XENIA_EDGE_CACHE}',
        f'--log_file={log_file}',
        '--gpu=vulkan',
        '--hid=sdl',
        '--apu=sdl',
        '--discord=false',
        *settings(config, display),
    ]
    if not configure:
        args.append(resolve_playlist(rom))
    # Keeps the advanced game options in step with Batocera's own menu for
    # xenia-edge, which an update can change, for when EmulationStation next
    # starts. Never in the way of the launch.
    try:
        xenia_edge_menu.write_menu()
    except Exception as e:  # noqa: BLE001
        _logger.warning('Could not update the advanced game options: %s', e)

    env = {
        # Xenia's window is GTK, run on X11 (XWayland under Batocera 44's
        # Wayland session), where its fullscreen and menu handling are tested.
        'GDK_BACKEND': 'x11',
    }
    # Xenia Edge turns MangoHud on only for games it starts in a process of their
    # own, not one given on its command line, so the layer is turned on here.
    if _get_bool(config, 'xenia_edge_mangohud', None,
                 xenia_setting('Linux', 'use_mangohud', False)):
        env['MANGOHUD'] = '1'
    return args, env
