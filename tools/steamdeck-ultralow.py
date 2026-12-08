#!/usr/bin/env python3
"""Apply the reversible Steam Deck Ultra Low preset to an existing LARP install."""
import argparse
from pathlib import Path
import shutil
import re
from datetime import datetime

PICTURE = {
    "resolution": "1280x720", "frame_rate": "30", "upscaler": "fsr",
    "upscaler_mode": "ultra performance", "upscaler_sharpening": "off",
    "frame_generation": "off", "frame_generator": "fsr", "reflex": "off",
    "antilag2": "off", "texture_detail": "2 levels down", "scaling_mode": "1/2",
    "taa": "0", "motion_blur": "off",
}
UNTESTED = {
    **dict.fromkeys("directional_shadow_quality local_shadow_quality mirror_quality particle_quality reflection_quality subsurface_scatter_quality tessellation texture_quality volumetrics_quality water_quality alpha_transmission bvh_quality decal_quality deepsurface_quality fur_display_quality hair_gpu_memory_budget hair_simulation_quality texture_streaming_quality ped_max_texture_quality ped_prop_max_texture_quality pom_quality rt_directional_shadows rt_local_shadows shadow_alpha_shadow_quality shadow_grass_shadows shadow_soft_shadows tree_quality imposter_quality vehicle_max_texture_quality volumetrics_lighting_quality water_lighting_quality water_simulation_quality water_surface_wave_sim_quality water_tessellation_quality weapon_max_texture_quality".split(), "low"),
    **dict.fromkeys("rt_lod_light_shadows rt_dynamic_shadows shadow_alpha_tinted_shadows shadow_long_shadows shadow_particle_shadows tree_tessellation_enabled volumetrics_raymarch_resolution_unclamped water_reflection_ssr map_msaa".split(), "off"),
    "global_illumination_quality": "medium", "grass_lod": "0.25",
    "lod_scale": "0.5", "decoration_resolution_shift": "2",
    "max_tex_upgrades_per_frame": "2", "lens_flares_screen_res_div_exponent": "3",
    "ssro_sample_count": "1", "water_reflection_res_x": "256",
    "water_reflection_res_y": "128", "manual_mip_bias": "0.5",
}
OPTIONS = {"frame_rate": "30", "stream_budget": "2048", "compile_threads": "default",
           "pipeline_hold": "all", "fg_proxy": "off", "xess_fg": "off"}

def apply(path, groups, stamp):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = path.read_text(encoding="utf-8-sig") if path.exists() else ""
    if path.exists():
        shutil.copy2(path, path.with_name(path.name + ".before-deck-" + stamp))
    for section, values in groups:
        missing = []
        for key, value in values.items():
            pattern = r"(?m)^\s*" + re.escape(key) + r"\s*=.*$"
            # Avoid consuming adjacent blank lines.
            pattern = pattern.replace(r"\s*", r"[ \t]*")
            text, count = re.subn(pattern, lambda _: f"{key} = {value}", text)
            if not count:
                missing.append(f"{key} = {value}")
        if missing:
            text = text.rstrip() + "\n\n" + (f"[{section}]\n" if section else "") + "\n".join(missing) + "\n"
    tmp = path.with_name(path.name + ".deck-new")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    print("Updated", path)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("install", type=Path)
    a = p.parse_args()
    root = a.install.expanduser().resolve()
    if not (root / "bin/larp.exe").is_file():
        p.error("Expected an existing LARP install with bin/larp.exe")
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
    apply(root / "data/7952987A/settings.ini", [("picture", PICTURE), ("untested", UNTESTED)], stamp)
    apply(root / "options.ini", [(None, OPTIONS)], stamp)
    print("Keep your cache and saves. For direct Steam launches use --stream-budget 2048 and LARP_PRELOAD_THREADS=4 LARP_PIPELINE_HOLD=all LARP_FSR_FG_PROXY=0 LARP_XESS_FG=0.")

if __name__ == "__main__":
    main()
