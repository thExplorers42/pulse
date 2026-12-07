# First Response: v2 asset credits

Built 2026-12-08 with Blender 5.2.3 (GPL; outputs are ours), headless, from the v1 scripts.

- **v2/manikin.glb** (CPR training manikin with `Compress` morph target): MakeHuman base mesh, targets and system assets via MPFB 2.0.18 (MakeHuman Community, http://static.makehumancommunity.org/mpfb.html), licence CC0 1.0 (https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md). Neutral average adult, no real person's likeness. Skin colour, landmark hints, morph target and AO bake by our script. Script: tools/blender/build_manikin_v2.py (+ tools/blender/fr_common.py).
- **v2/mat.glb** (padded folding training mat, fabric look): geometry procedural, ours. Texture: ambientCG **Fabric030** (https://ambientcg.com/view?id=Fabric030), 1K-JPG set (Color + NormalGL), downloaded from https://ambientcg.com/get?file=Fabric030_1K-JPG.zip on 2026-12-08. Licence **CC0 1.0** (ambientCG: "All assets are released under the Creative Commons CC0 license", https://docs.ambientcg.com/license/). Colour map tinted to #8FA3B8 by our script. Script: tools/blender/build_mat_v2.py.
- **Previews** (v2/*-preview*.png): tools/blender/preview_glb.py (Eevee).
- ghost_hands.glb (nodes GhostHands, GhostShell): base mesh from MakeHuman via MPFB 2 (CC0), neutral adult macro, game_engine rig; CPR interlaced-grip pose, forearm cut/cap, outline shell and export by the First Response build script tools/blender/build_ghost_hands.py.
