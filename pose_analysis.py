
import math
import csv
from pathlib import Path

from rosbags.highlevel import AnyReader
from rosbags.typesys import Stores, get_typestore


def euler_from_quaternion(q):
    """Konversi quaternion ke roll, pitch, yaw."""
    x, y, z, w = q

    yaw = math.atan2(
        2.0 * (w * z + x * y),
        1.0 - 2.0 * (y * y + z * z)
    )
    return yaw


def angle_difference(a, b):
    """Selisih sudut dengan memperhatikan batas -pi dan pi."""
    return abs(math.atan2(math.sin(a - b), math.cos(a - b)))


bag_path = Path(input("Masukkan lokasi mission.bag: ").strip().strip('"'))

if not bag_path.exists():
    raise FileNotFoundError("File mission.bag tidak ditemukan!")

typestore = get_typestore(Stores.ROS1_NOETIC)

samples = []

with AnyReader([bag_path], default_typestore=typestore) as reader:
    odom_connections = [
        connection
        for connection in reader.connections
        if connection.topic == "/odom"
    ]

    if not odom_connections:
        raise RuntimeError("Topik /odom tidak ditemukan dalam bag!")

    for connection, timestamp, rawdata in reader.messages(
        connections=odom_connections
    ):
        msg = reader.deserialize(rawdata, connection.msgtype)

        orientation = msg.pose.pose.orientation

        samples.append({
            "timestamp": timestamp,
            "qx": orientation.x,
            "qy": orientation.y,
            "qz": orientation.z,
            "qw": orientation.w
        })

if len(samples) < 3:
    raise RuntimeError("Jumlah data /odom kurang dari tiga!")

# Ambil tiga sampel yang tersebar sepanjang rekaman
indices = [
    0,
    len(samples) // 2,
    len(samples) - 1
]

first_time = samples[0]["timestamp"]

results = []

for number, index in enumerate(indices, start=1):
    sample = samples[index]

    qx = sample["qx"]
    qy = sample["qy"]
    qz = sample["qz"]
    qw = sample["qw"]

    # Yaw manual untuk orientasi planar
    yaw_manual = 2.0 * math.atan2(qz, qw)

    # Yaw menggunakan konversi quaternion
    yaw_tf = euler_from_quaternion([qx, qy, qz, qw])

    difference = angle_difference(yaw_manual, yaw_tf)

    # Waktu relatif terhadap awal rekaman
    time_sec = (sample["timestamp"] - first_time) / 1e9

    results.append({
        "No": number,
        "Waktu (s)": round(time_sec, 3),
        "qz": qz,
        "qw": qw,
        "Theta manual (rad)": yaw_manual,
        "Theta tf (rad)": yaw_tf,
        "Selisih (rad)": difference
    })

# Simpan hasil ke CSV
output_path = bag_path.parent / "tabel_5_1.csv"

with open(output_path, "w", newline="", encoding="utf-8-sig") as file:
    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)

# Tampilkan hasil
print("\n=== TABEL 5.1: PERBANDINGAN YAW ===")

for row in results:
    print(
        f"\nSampel {row['No']}"
        f"\nWaktu       : {row['Waktu (s)']:.3f} s"
        f"\nqz          : {row['qz']:.8f}"
        f"\nqw          : {row['qw']:.8f}"
        f"\nYaw manual  : {row['Theta manual (rad)']:.8f}"
        f"\nYaw tf      : {row['Theta tf (rad)']:.8f}"
        f"\nSelisih     : {row['Selisih (rad)']:.10f} rad"
    )

print(f"\nFile CSV berhasil dibuat: {output_path}")
