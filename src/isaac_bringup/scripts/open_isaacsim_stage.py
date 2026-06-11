# SPDX-FileCopyrightText: Copyright (c) 2025 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Script to open a USD stage in Isaac Sim (in standard gui mode). This script along with its arguments are automatically passed to Isaac Sim via the ROS2 launch workflow"""

import os

import carb
import argparse
import omni.usd
import asyncio
import omni.client
import omni.kit.async_engine
import omni.timeline

OMNI_ANIM_PEOPLE_COMMAND_PATH = "/exts/omni.anim.people/command_settings/command_file_path"
OMNI_ANIM_PEOPLE_NAVMESH_ENABLED = "/exts/omni.anim.people/navigation_settings/navmesh_enabled"
OMNI_ANIM_PEOPLE_CHARACTER_ROOT = "/persistent/exts/omni.anim.people/character_prim_path"
OMNI_ANIM_PEOPLE_EXT = "omni.anim.people"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--path', type=str, required=True, help='The path to USD stage')
    
    # Add the --start-on-play option
    # If --start-on-play is specified, it sets the value to True
    parser.add_argument('--start-on-play', action='store_true',
                        help='If present, to true.')
    parser.add_argument(
        '--bake-navmesh',
        action='store_true',
        help='Bake navigation mesh after the stage loads (required for Actor SDG random commands).',
    )

    try:
        options = parser.parse_args()
    except Exception as e:
        carb.log_error(str(e))
        return

    omni.kit.async_engine.run_coroutine(
        open_stage_async(options.path, options.start_on_play, options.bake_navmesh)
    )

async def ensure_people_extension_async():
    """Enable omni.anim.people before character scripts run."""
    import omni.kit.app

    ext_mgr = omni.kit.app.get_app().get_extension_manager()
    if not ext_mgr.is_extension_enabled(OMNI_ANIM_PEOPLE_EXT):
        ext_mgr.set_extension_enabled_immediate(OMNI_ANIM_PEOPLE_EXT, True)
        for _ in range(60):
            await omni.kit.app.get_app().next_update_async()


def configure_character_command_file(usd_path: str) -> bool:
    """Point omni.anim.people at a command file beside the opened stage (if present)."""
    stage_dir = os.path.dirname(os.path.abspath(usd_path))
    settings = carb.settings.get_settings()
    settings.set(OMNI_ANIM_PEOPLE_CHARACTER_ROOT, "/World/Characters")
    settings.set(OMNI_ANIM_PEOPLE_NAVMESH_ENABLED, True)

    for name in ("command.txt", "default_command.txt"):
        command_file = os.path.join(stage_dir, name)
        if os.path.isfile(command_file):
            settings.set(OMNI_ANIM_PEOPLE_COMMAND_PATH, command_file)
            carb.log_info(f"Character command file set to: {command_file}")
            return True
    carb.log_warn(
        f"No command.txt found in {stage_dir}. "
        "Characters with character_behavior.py will warn until Actor SDG sets a command file."
    )
    return False

async def bake_navmesh_async():
    """Bake navmesh for Actor SDG / omni.anim.navigation (Walkable area sampling)."""
    try:
        import omni.kit.app

        ext_mgr = omni.kit.app.get_app().get_extension_manager()
        ext_id = "omni.anim.navigation.core"
        if not ext_mgr.is_extension_enabled(ext_id):
            ext_mgr.set_extension_enabled_immediate(ext_id, True)
            for _ in range(60):
                await omni.kit.app.get_app().next_update_async()

        import omni.anim.navigation.core as nav

        inav = nav.acquire_interface()
        inav.start_navmesh_baking_and_wait()
        navmesh = inav.get_navmesh()
        if navmesh is None:
            carb.log_error(
                "NavMesh bake failed. Actor SDG cannot generate random commands without a navmesh. "
                "Ensure /World/Navmesh/NavMeshIncludeVolume covers walkable floor geometry, "
                "then bake manually via Window > Animation > Navigation > Bake NavMesh."
            )
        else:
            carb.log_info(
                f"NavMesh baked successfully ({navmesh.get_area_count()} area(s)). "
                "Actor SDG random command generation is ready."
            )
    except Exception as e:
        carb.log_error(f"NavMesh bake error: {e}")

async def open_stage_async(path: str, start_on_play: bool, bake_navmesh: bool):
    timeline_interface = None
    if start_on_play:
        timeline_interface = omni.timeline.get_timeline_interface()
    
    async def _open_stage_internal(path):
        is_stage_with_session = False
        try:
            import omni.kit.usd.layers as layers
            live_session_name = layers.get_live_session_name_from_shared_link(path)
            is_stage_with_session = live_session_name is not None
        except Exception:
            pass

        if is_stage_with_session:
            # Try to open the stage with specified live session.
            (success, error) = await layers.get_live_syncing().open_stage_with_live_session_async(path)
        else:
            # Otherwise, use normal stage open.
            (success, error) = await omni.usd.get_context().open_stage_async(path)
        
        if not success:
            carb.log_error(f"Failed to open stage {path}: {error}.")
        else:
            configure_character_command_file(path)
            await ensure_people_extension_async()

            # Let prims and references finish resolving before navmesh bake / play.
            for _ in range(15):
                await omni.kit.app.get_app().next_update_async()

            # Navmesh must exist before Play — GoTo commands fail if characters start first.
            if bake_navmesh:
                await bake_navmesh_async()
                for _ in range(5):
                    await omni.kit.app.get_app().next_update_async()

            if timeline_interface is not None:
                timeline_interface.play()
                print("Stage loaded and simulation is playing.")
    result, _ = await omni.client.stat_async(path)
    if result == omni.client.Result.OK:
        await _open_stage_internal(path)

        return

    broken_url = omni.client.break_url(path)
    if broken_url.scheme == 'omniverse':
        # Attempt to connect to nucleus server before opening stage
        try:
            from omni.kit.widget.nucleus_connector import get_nucleus_connector
            nucleus_connector = get_nucleus_connector()
        except Exception:
            carb.log_warn("Open stage: Could not import Nucleus connector.")
            return

        server_url = omni.client.make_url(scheme='omniverse', host=broken_url.host)
        nucleus_connector.connect(
            broken_url.host, server_url,
            on_success_fn=lambda *_: asyncio.ensure_future(_open_stage_internal(path)),
            on_failed_fn=lambda *_: carb.log_error(f"Open stage: Failed to connect to server '{server_url}'.")
        )
    else:
        carb.log_warn(f"Open stage: Could not open non-existent url '{path}'.")


main()
