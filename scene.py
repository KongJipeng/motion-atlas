import mjviser
import mujoco as mj
import numpy as np
import trimesh
import viser

VIEWS = {"angle": -0.55, "front": 0, "side": -np.pi / 2}


class Human:
    def __init__(self, api, body):
        names = body.names
        self.parents = body.parents[1:]

        def radius(n):
            if "Toe" in n:
                return 0.022
            if n == "Head":
                return 0.095
            if n.endswith("Hand"):
                return 0.048
            if "Spine" in n or n in ("Hips", "Chest"):
                return 0.049
            return 0.037

        radii = np.array(list(map(radius, names)))
        self.width = np.minimum(radii[1:], radii[self.parents]) * 0.73

        def batch(name, mesh, scale, colors):
            n = len(scale)
            return api.add_batched_meshes_simple(
                "/human/" + name,
                mesh.vertices,
                mesh.faces,
                np.tile([1.0, 0, 0, 0], (n, 1)),
                np.zeros((n, 3)),
                batched_scales=scale,
                batched_colors=np.array(colors, dtype=np.uint8),
                lod="off",
            )

        self.joints = batch(
            "joints",
            trimesh.creation.icosphere(subdivisions=2, radius=1),
            radii,
            [(19, 83, 90) if n != "Head" else (17, 161, 147) for n in names],
        )
        self.bones = batch(
            "bones",
            trimesh.creation.cylinder(radius=1, height=1, sections=20),
            np.ones((len(self.parents), 3)),
            [
                (16, 167, 151) if n.startswith("Left") else (14, 130, 134)
                for n in names[1:]
            ],
        )

    def update(self, xyz):
        start = xyz[self.parents]
        diff = xyz[1:] - start
        lengths = np.linalg.norm(diff, axis=1)
        x, y, z = diff.T
        quat = np.column_stack((lengths + z, -y, x, np.zeros_like(z)))
        norm = np.linalg.norm(quat, axis=1)
        quat[norm < 1e-9] = [0, 1, 0, 0]
        quat /= np.linalg.norm(quat, axis=1, keepdims=True)
        self.joints.batched_positions = xyz
        self.bones.batched_positions = (start + xyz[1:]) / 2
        self.bones.batched_wxyzs = quat
        self.bones.batched_scales = np.column_stack(
            (self.width, self.width, np.maximum(lengths, 1e-6))
        )


def framing(clip):
    if clip.entry.source not in ("BONES-SEED", "N2"):
        return 0.83, 3.7
    z = clip.body.xyz[:, :, 2]
    low = min(0, float(z.min()) - 0.08)
    high = max(float(z.max()) + 0.12, float(clip.qpos[:, 2].max()) + 0.8)
    if high <= 2.1 and low >= -0.28:
        return 0.83, 3.7
    return (high + low) / 2, max(3.7, 2.04 * (high - low))


class Scene:
    def __init__(self):
        self.server = viser.ViserServer(host="127.0.0.1", port=0, verbose=False)
        self.server.gui.configure_theme(show_logo=False, show_share_button=False)
        self.kind = None
        self.focus, self.distance = 0.83, 3.7
        self.view = "angle"
        self.server.on_client_connect(self.connect)

    @staticmethod
    def fit(camera):
        if camera.image_height and camera.image_width:
            camera.fov = 2 * np.arctan(
                np.tan(np.deg2rad(17.5)) * max(1, 1.37 / camera.aspect)
            )

    def connect(self, client):
        self.camera(client)
        client.camera.on_update(self.fit)

    def camera(self, client):
        a = VIEWS[self.view]
        client.camera.up_direction = (0, 0, 1)
        d = self.distance
        client.camera.position = (d * np.cos(a), d * np.sin(a), self.focus + 0.2 * d)
        client.camera.look_at = (0, 0, self.focus)
        self.fit(client.camera)

    def reset_camera(self, name):
        self.view = name
        for client in self.server.get_clients().values():
            self.camera(client)

    def prepare(self, clip):
        api = self.server.scene
        if self.kind != clip.kind or self.mj.mj_model is not clip.mj_model:
            api.reset()
            api.world_axes.visible = False
            bg = np.linspace([231, 238, 241], [252, 253, 254], 96).astype(np.uint8)
            api.set_background_image(
                np.repeat(bg[:, None, :], 16, axis=1), format="png"
            )
            self.grid = api.add_grid(
                "/floor",
                infinite_grid=True,
                cell_size=0.25,
                section_size=1,
                cell_color=(207, 217, 222),
                section_color=(180, 195, 201),
                plane_color=(242, 246, 248),
                plane_opacity=0.86,
                fade_distance=14,
                shadow_opacity=0.26,
            )
            self.robot = api.add_frame("/bodies", show_axes=False)
            self.mj = mjviser.ViserMujocoScene(self.server, clip.mj_model, num_envs=1)
            self.kind = clip.kind
            self.human = None
        if self.human:
            self.human.remove()
            self.human = None
        if clip.body:
            self.human = api.add_frame("/human", show_axes=False)
            self.figure = Human(api, clip.body)
        self.clip = clip
        bounds = framing(clip)
        if bounds != (self.focus, self.distance):
            self.focus, self.distance = bounds
            self.reset_camera(self.view)

    def render(self, frame, mode, center, grid):
        clip = self.clip
        a = VIEWS[self.view]
        shift = np.array([-np.sin(a), np.cos(a), 0]) * (
            0.84 * np.sqrt(self.distance / 3.7) if mode == "pair" else 0
        )
        with self.server.atomic():
            self.grid.visible = grid
            self.robot.visible = mode != "human"
            if self.human:
                self.human.visible = mode != "robot"
                if self.human.visible:
                    xyz = clip.body.xyz[frame] - shift
                    if center:
                        xyz[:, :2] -= clip.body.xyz[frame, 0, :2]
                    self.figure.update(xyz)
            if self.robot.visible:
                d = self.mj.mj_data
                d.qpos[:] = clip.qpos[frame]
                if center:
                    d.qpos[:2] = 0
                d.qpos[:3] += shift
                mj.mj_kinematics(self.mj.mj_model, d)
                self.mj.update_from_mjdata(d)
