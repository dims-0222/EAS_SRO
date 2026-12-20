
import math
import bisect
from pathlib import Path

import yaml
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
from rosbags.highlevel import AnyReader
from rosbags.typesys import Stores, get_typestore


# Lokasi file
folder = Path(__file__).resolve().parent
bag_path = folder / "mission.bag"
yaml_path = folder / "map.yaml"

if not bag_path.exists():
    raise FileNotFoundError("mission.bag tidak ditemukan!")

if not yaml_path.exists():
    raise FileNotFoundError("map.yaml tidak ditemukan!")

# Baca konfigurasi peta
with open(yaml_path, "r") as f:
    map_info = yaml.safe_load(f)

resolution = map_info["resolution"]
origin_x, origin_y, _ = map_info["origin"]

# Gunakan map.pgm di folder skrip
map_image = Image.open(folder / "map.pgm").convert("L")
map_array = np.array(map_image)
height, width = map_array.shape

# Typestore ROS Noetic
typestore = get_typestore(Stores.ROS1_NOETIC)

odom_data = []
amcl_data = []
map_odom_tf = []

def get_yaw(q):
    return math.atan2(
        2 * (q.w * q.z + q.x * q.y),
        1 - 2 * (q.y**2 + q.z**2)
    )

# Baca data rosbag
with AnyReader([bag_path], default_typestore=typestore) as reader:

    for connection, timestamp, rawdata in reader.messages():

        msg = reader.deserialize(rawdata, connection.msgtype)

        if connection.topic == "/odom":
            p = msg.pose.pose.position
            odom_data.append((timestamp, p.x, p.y))

        elif connection.topic == "/amcl_pose":
            p = msg.pose.pose.position
            amcl_data.append((timestamp, p.x, p.y))

        elif connection.topic == "/tf":
            for transform in msg.transforms:
                if (
                    transform.header.frame_id == "map"
                    and transform.child_frame_id == "odom"
                ):
                    t = transform.transform.translation
                    q = transform.transform.rotation

                    map_odom_tf.append((
                        timestamp,
                        t.x,
                        t.y,
                        get_yaw(q)
                    ))

if not odom_data or not amcl_data or not map_odom_tf:
    raise RuntimeError(
        "Data /odom, /amcl_pose, atau TF map->odom tidak lengkap!"
    )

# Urutkan transformasi berdasarkan timestamp
map_odom_tf.sort(key=lambda item: item[0])
tf_times = [item[0] for item in map_odom_tf]

# Transformasikan odom ke frame map
odom_map_x = []
odom_map_y = []

for timestamp, x, y in odom_data:

    index = bisect.bisect_right(tf_times, timestamp) - 1

    if index < 0:
        index = 0

    _, tx, ty, yaw = map_odom_tf[index]

    x_map = tx + math.cos(yaw) * x - math.sin(yaw) * y
    y_map = ty + math.sin(yaw) * x + math.cos(yaw) * y

    odom_map_x.append(x_map)
    odom_map_y.append(y_map)

# Koordinat AMCL sudah dalam frame map
amcl_x = [item[1] for item in amcl_data]
amcl_y = [item[2] for item in amcl_data]

# Ukuran peta dalam meter
map_width = width * resolution
map_height = height * resolution

# Plot
fig, ax = plt.subplots(figsize=(10, 9))

ax.imshow(
    map_array,
    cmap="gray",
    origin="lower",
    extent=[
        origin_x,
        origin_x + map_width,
        origin_y,
        origin_y + map_height
    ]
)

ax.plot(
    odom_map_x, odom_map_y,
    color="red",
    linewidth=1.5,
    label="Odometry (/odom)"
)

ax.plot(
    amcl_x, amcl_y,
    color="blue",
    linewidth=1.5,
    label="AMCL (/amcl_pose)"
)

# Panah arah lintasan pada beberapa titik
def add_arrows(x, y, color):
    step = max(1, len(x) // 12)
    indices = range(0, len(x) - 1, step)

    for i in indices:
        dx = x[i + 1] - x[i]
        dy = y[i + 1] - y[i]

        ax.quiver(
            x[i], y[i], dx, dy,
            angles="xy",
            scale_units="xy",
            scale=1,
            color=color,
            width=0.003
        )

add_arrows(odom_map_x, odom_map_y, "red")
add_arrows(amcl_x, amcl_y, "blue")

ax.set_title("Perbandingan Lintasan Odometry dan AMCL")
ax.set_xlabel("Posisi X (m)")
ax.set_ylabel("Posisi Y (m)")
ax.legend()
ax.grid(True, alpha=0.3)
ax.set_aspect("equal")

plt.tight_layout()

output = folder / "Gambar_5_1.png"
plt.savefig(output, dpi=300, bbox_inches="tight")

print("Plot berhasil dibuat:", output)
print("Jumlah data odom:", len(odom_data))
print("Jumlah data AMCL:", len(amcl_data))
print("Jumlah transformasi map->odom:", len(map_odom_tf))

plt.show()
