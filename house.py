"""Writes house.xml: a small flat with walls and furniture, and a round robot with a laser."""

WALLS = [  # x, y, half length x, half length y   (meters)
    (0, 3, 4, 0.05), (0, -3, 4, 0.05), (4, 0, 0.05, 3), (-4, 0, 0.05, 3),
    (-1, 1.9, 0.05, 1.1), (-1, -1.95, 0.05, 1.05), (1.5, -0.6, 0.05, 1.0), (2.9, 0.4, 1.1, 0.05), (1.5, 2.45, 0.05, 0.55),
]
THINGS = [  # x, y, size x, size y, height, color
    (-3.2, 2.3, 0.6, 0.4, 0.45, "0.55 0.38 0.25"), (-3.3, -2.3, 0.45, 0.5, 0.5, "0.25 0.45 0.60"), (0.2, -2.5, 0.5, 0.3, 0.5, "0.80 0.62 0.35"),
    (3.3, -2.4, 0.4, 0.4, 0.6, "0.60 0.30 0.30"), (3.3, 2.4, 0.5, 0.35, 0.45, "0.35 0.55 0.38"), (0.3, 2.6, 0.35, 0.25, 0.7, "0.50 0.45 0.60"),
]
ROUND = [(-2.5, -0.1, 0.22, 0.5, "0.85 0.45 0.15"), (2.8, -1.0, 0.25, 0.4, "0.85 0.75 0.30"), (0.2, 0.9, 0.18, 0.6, "0.30 0.60 0.60")]

g = [f'<geom type="box" pos="{x} {y} 0.4" size="{a} {b} 0.4" rgba="0.88 0.88 0.85 1"/>' for x, y, a, b in WALLS]
g += [f'<geom type="box" pos="{x} {y} {h / 2}" size="{a} {b} {h / 2}" rgba="{c} 1"/>' for x, y, a, b, h, c in THINGS]
g += [f'<geom type="cylinder" pos="{x} {y} {h / 2}" size="{r} {h / 2}" rgba="{c} 1"/>' for x, y, r, h, c in ROUND]
NL = "\n    "
open("house.xml", "w").write(f"""<mujoco>
  <option timestep="0.002" cone="elliptic" impratio="10"/>
  <compiler texturedir="room"/>
  <visual>
    <headlight ambient="0.42 0.42 0.42" diffuse="0.2 0.2 0.2" specular="0 0 0"/>
    <global offwidth="1920" offheight="1080"/>
    <quality shadowsize="8192" offsamples="8"/>
  </visual>
  <asset>
    <texture name="sky" type="skybox" builtin="flat" rgb1="0.06 0.08 0.16" width="64" height="64"/>
    <texture name="wood" type="2d" file="floor.png"/>
    <material name="wood" texture="wood" texrepeat="0.33 0.33" texuniform="true"/>
  </asset>
  <worldbody>
    <light directional="true" pos="0 -2 8" dir="0.25 0.3 -1" diffuse="0.65 0.62 0.55" specular="0.1 0.1 0.1"/>
    <geom type="plane" size="4.05 3.05 0.1" material="wood" friction="1"/>
    {NL.join(g)}
    <body name="robot" pos="-3 1.2 0.05">
      <freejoint/>
      <geom type="cylinder" pos="0 0 0.04" size="0.17 0.035" mass="2.5" rgba="0.95 0.5 0.13 1"/>
      <geom type="cylinder" pos="0 0 0.08" size="0.15 0.006" mass="0.1" rgba="0.95 0.95 0.95 1"/>
      <geom type="cylinder" pos="0 0 0.115" size="0.045 0.03" mass="0.1" rgba="0.12 0.13 0.18 1"/>
      <geom type="box" pos="0.16 0 0.045" size="0.015 0.05 0.015" mass="0.01" rgba="0.4 0.95 1 1" contype="0" conaffinity="0"/>
      <geom type="sphere" pos="-0.12 0 -0.029" size="0.02" mass="0.1" friction="0.01" priority="1"/>
      <geom type="sphere" pos="0.12 0 -0.029" size="0.02" mass="0.1" friction="0.01" priority="1"/>
      <site name="laser" pos="0 0 0.115" size="0.001"/>
      <body name="left" pos="0 0.14 0">
        <joint name="left" axis="0 1 0" damping="0.01"/>
        <geom type="cylinder" zaxis="0 1 0" size="0.05 0.015" mass="0.1" rgba="0.13 0.14 0.17 1" contype="0" conaffinity="0"/>
        <geom type="sphere" size="0.05" mass="0.01" friction="1" rgba="0 0 0 0"/>
      </body>
      <body name="right" pos="0 -0.14 0">
        <joint name="right" axis="0 1 0" damping="0.01"/>
        <geom type="cylinder" zaxis="0 1 0" size="0.05 0.015" mass="0.1" rgba="0.13 0.14 0.17 1" contype="0" conaffinity="0"/>
        <geom type="sphere" size="0.05" mass="0.01" friction="1" rgba="0 0 0 0"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <velocity joint="left" kv="0.5" forcerange="-1 1"/>
    <velocity joint="right" kv="0.5" forcerange="-1 1"/>
  </actuator>
</mujoco>
""")
