# Asset attribution

## Local library recordings

The BONES-SEED screenshots and recordings show search results and a short rendered comparison. [Motion Data by Bones Studio](https://bones.studio/). Use of the underlying dataset is subject to the [BONES Motion Capture Dataset License Agreement](https://huggingface.co/datasets/bones-studio/seed/blob/main/LICENSE.md).

The LAFAN1 recordings show the library panel searching a local index of [Ubisoft La Forge’s LAFAN1](https://github.com/ubisoft/ubisoft-laforge-animation-dataset). The dataset is distributed by Ubisoft under [CC BY-NC-ND 4.0](https://creativecommons.org/licenses/by-nc-nd/4.0/). Neither dataset nor its index is included here.

## Bundled motion excerpts and GIFs

Credit **The 100STYLE Dataset — Ian Mason**. The [original dataset](https://www.ianxmason.com/100style/) and [Daniel Holden’s BVH retarget](https://github.com/orangeduck/100style-retarget) are available under [Creative Commons Attribution 4.0 International](https://creativecommons.org/licenses/by/4.0/). See the [license text](https://creativecommons.org/licenses/by/4.0/legalcode).

The `demo/` BVHs are excerpts from the [retargeted BVH archive](https://theorangeduck.com/media/uploads/Geno/100style-retarget/bvh.zip). [clips.csv](demo/clips.csv) records each input filename and zero-based starting frame. We retained every second frame from a 288-frame window, removed the finger chains, and rounded the channel values. Each output has 144 frames at 30 Hz. No skinned character mesh is included.

The paired NPZ tracks were created for Motion Atlas by fitting G1 joint angles to the recorded limb directions with damped inverse kinematics, limiting joint excursions, smoothing the trajectories and estimating the ground offset. The GIFs show these adaptations. Preserve the attribution, link to the license and indicate further changes when sharing the motion data. The original authors do not endorse this project.

For research, cite Ian Mason, Sebastian Starke and Taku Komura (2022), [Real-Time Style Modelling of Human Locomotion via Feature-Wise Transformations and Local Motion Phases](https://doi.org/10.1145/3522618).

## Unitree G1

The bundled [MJCF and STL assets](assets/unitree_g1/) are copied unchanged from [mjlab at ee7df032](https://github.com/mujocolab/mjlab/tree/ee7df0329cac999e9dec69415ee2346151fc9be9/src/mjlab/asset_zoo/robots/unitree_g1/xmls).

- The mjlab Developers, [Apache License 2.0](assets/unitree_g1/LICENSE-mjlab).
- HangZhou YuShu TECHNOLOGY CO., LTD. (Unitree Robotics), [BSD 3-Clause notice](assets/unitree_g1/LICENSE-Unitree). See the [Unitree G1 model attribution](https://github.com/google-deepmind/mujoco_menagerie/tree/main/unitree_g1).

These notices apply to the indicated third-party materials. External datasets loaded from the user's own directories are not bundled.
