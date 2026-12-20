# EAS Sistem Robot Otonom
## Robot Patroli Otonom TurtleBot3

Repository ini berisi dokumentasi, konfigurasi, source code, dan hasil eksperimen Evaluasi Akhir Semester (EAS) mata kuliah Sistem Robot Otonom.

Proyek ini mengembangkan sistem Robot Patroli Otonom menggunakan TurtleBot3 Burger pada lingkungan simulasi Gazebo dengan ROS 1 Noetic. Sistem dirancang agar robot mampu melakukan pemetaan lingkungan, lokalisasi, navigasi, pemantauan keselamatan, dan menjalankan misi patroli secara otomatis.

---

## 1. Lingkungan Pengembangan

| Komponen | Versi/Konfigurasi |
|---|---|
| Operating System | Ubuntu 20.04 |
| ROS Distribution | ROS Noetic |
| Robot | TurtleBot3 Burger |
| Simulator | Gazebo |
| SLAM | GMapping |
| Localization | AMCL |
| Navigation | Move Base |
| Path Planning | Global Planner dan DWA Local Planner |
| World | turtlebot3_house |
| Programming Language | Python 3 |

---

## 2. Arsitektur Sistem

Sistem menggunakan konsep **Sense–Think–Act**.

### Sense
Robot menerima informasi lingkungan melalui:
- LiDAR (`/scan`) untuk mendeteksi objek dan penghalang.
- Odometri (`/odom`) untuk memperoleh estimasi pergerakan robot.
- AMCL (`/amcl_pose`) untuk memperoleh estimasi posisi robot pada peta.
- Transformasi koordinat melalui `/tf` dan `/tf_static`.

### Think
Informasi sensor diproses oleh beberapa komponen:
- AMCL untuk lokalisasi robot.
- Move Base untuk perencanaan dan eksekusi navigasi.
- Mission Manager untuk mengatur urutan waypoint patroli.
- Safety Monitor untuk memantau jarak penghalang.
- Path Metrics untuk mengumpulkan informasi perjalanan robot.

### Act
Robot menerima perintah kecepatan melalui `/cmd_vel` untuk bergerak menuju titik patroli yang telah ditentukan.

---

## 3. Implementasi Perangkat Lunak

Package ROS yang dikembangkan:

`eas_5022231182`

Package ini memiliki tiga node utama.

| Node | Fungsi |
|---|---|
| `mission_manager.py` | Mengatur urutan waypoint, mengirim navigation goal melalui actionlib, serta menyediakan layanan mulai dan berhenti patroli. |
| `safety_monitor.py` | Memantau data LiDAR dari `/scan`, menghitung jarak penghalang terdekat, dan menerbitkan status keselamatan. |
| `path_metrics.py` | Mengumpulkan metrik perjalanan berdasarkan data odometri. |

### Custom Message

`ObstacleStatus.msg`

```text
std_msgs/Header header
float32 nearest_distance
bool obstacle_detected
string status
```

Message ini digunakan untuk mengirimkan informasi jarak penghalang terdekat dan status deteksi objek.

Topic:
`/obstacle_status`

### Custom Services

**StartPatrol.srv**

```text
bool start
---
bool success
string message
```

Service:
`/start_patrol`

Digunakan untuk memulai misi patroli.

**StopPatrol.srv**

```text
bool stop
---
bool success
string message
```

Service:
`/stop_patrol`

Digunakan untuk meminta penghentian misi patroli.

### Konfigurasi Waypoint

Titik patroli disimpan dalam file:

`config/patrol_points.yaml`

Konfigurasi ini memungkinkan koordinat dan orientasi waypoint diatur tanpa mengubah source code Mission Manager.

Sistem menggunakan empat waypoint yang disusun secara berurutan dan kembali ke titik awal setelah seluruh waypoint tercapai.

---

## 4. Pemetaan Lingkungan (SLAM)

Pemetaan dilakukan menggunakan algoritma GMapping pada lingkungan simulasi `turtlebot3_house`.

Data LiDAR dan odometri digunakan untuk membangun representasi peta lingkungan.

### Parameter Peta

| Parameter | Nilai |
|---|---|
| Resolution | 0.05 m/cell |
| Width | 384 cells |
| Height | 384 cells |
| Ukuran peta | 19.2 × 19.2 meter |
| Origin | (-10, -10, 0) |
| Format | Occupancy Grid |

### Dokumentasi Gazebo

![Gazebo Simulation](gazeboss.png)

### Dokumentasi RViz

![RViz SLAM](srivss.png)

### Hasil Pemetaan

| File | Keterangan |
|---|---|
| `map.pgm` | Representasi visual peta hasil SLAM. |
| `map.yaml` | Metadata dan konfigurasi peta. |
| `mapping.bag` | Rekaman data proses pemetaan. |

Topik yang direkam pada eksperimen SLAM:

- `/scan`
- `/odom`
- `/tf`
- `/tf_static`

---

## 5. Navigasi dan Patroli Otonom

Setelah peta diperoleh, sistem menggunakan AMCL untuk memperkirakan posisi robot pada peta dan Move Base untuk melakukan navigasi menuju waypoint.

Misi patroli terdiri dari empat titik yang dikunjungi secara berurutan.

Urutan patroli:

```text
P1_Start
    |
    v
   P2
    |
    v
   P3
    |
    v
   P4
    |
    v
Kembali ke P1_Start
```

Misi dapat dimulai melalui custom service:

```bash
rosservice call /start_patrol "start: true"
```

Penghentian patroli dapat diminta melalui:

```bash
rosservice call /stop_patrol "stop: true"
```

### Hasil Pengujian

Pengujian patroli telah dilakukan pada simulasi Gazebo.

Hasil pemanggilan service:

```yaml
success: True
message: "Semua waypoint berhasil dicapai."
```

Verifikasi posisi akhir menggunakan `/amcl_pose` menunjukkan:

| Parameter | Nilai |
|---|---:|
| X waypoint awal | -4.282 m |
| Y waypoint awal | 2.412 m |
| X posisi akhir | -4.2501 m |
| Y posisi akhir | 2.4097 m |
| Jarak posisi akhir dari titik awal | ±0.032 m |

Hasil tersebut menunjukkan robot berhasil menyelesaikan urutan patroli dan kembali mendekati posisi awal dengan selisih sekitar 3.2 cm berdasarkan estimasi AMCL.

Rekaman eksperimen patroli disimpan dalam `mission.bag`.

Topik yang direkam:

- `/odom`
- `/amcl_pose`
- `/scan`
- `/cmd_vel`
- `/tf`
- `/tf_static`

---

## 6. Analisis Pose dan Transformasi

Analisis pose dilakukan menggunakan data odometri dan estimasi posisi AMCL.

Orientasi robot direpresentasikan menggunakan quaternion pada ROS.

Untuk memperoleh sudut yaw, digunakan fungsi:

```python
tf.transformations.euler_from_quaternion()
```

Hasil konversi dapat dibandingkan dengan perhitungan manual untuk memverifikasi orientasi robot.

Data `/odom` dan `/amcl_pose` digunakan untuk menganalisis perbedaan lintasan odometri dan estimasi posisi pada peta.

Odometri dapat mengalami akumulasi kesalahan seiring pergerakan robot, sedangkan AMCL menggunakan informasi sensor dan peta untuk memperbaiki estimasi posisi.

---

## 7. Struktur Repository

```text
EAS_SRO/
├── README.md
├── gazeboss.png
├── srivss.png
├── map.pgm
├── map.yaml
├── mapping.bag
├── mission.bag
└── eas_5022231182/
    ├── CMakeLists.txt
    ├── package.xml
    ├── launch/
    │   ├── navigation.launch
    │   └── mission.launch
    ├── config/
    │   └── patrol_points.yaml
    ├── msg/
    │   └── ObstacleStatus.msg
    ├── srv/
    │   ├── StartPatrol.srv
    │   └── StopPatrol.srv
    └── src/
        ├── mission_manager.py
        ├── safety_monitor.py
        └── path_metrics.py
```

---

## 8. Instalasi dan Menjalankan Sistem

### Persiapan Workspace

Pastikan ROS Noetic dan package TurtleBot3 telah terpasang.

Clone repository:

```bash
cd ~/catkin_ws/src
git clone https://github.com/dims-0222/EAS_SRO.git
```

Catatan: sesuaikan lokasi package `eas_5022231182` dengan struktur repository yang digunakan.

Build workspace:

```bash
cd ~/catkin_ws
catkin_make
```

Source workspace:

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash
```

Atur model robot:

```bash
export TURTLEBOT3_MODEL=burger
```

### Menjalankan Gazebo

```bash
roslaunch turtlebot3_gazebo turtlebot3_house.launch
```

### Menjalankan Sistem Patroli

Setelah Gazebo aktif dan robot berada pada lingkungan simulasi:

```bash
roslaunch eas_5022231182 mission.launch
```

Launch file tersebut menjalankan komponen navigasi, lokalisasi, dan node khusus sistem patroli.

Pastikan posisi awal robot telah diinisialisasi menggunakan fitur 2D Pose Estimate pada RViz apabila diperlukan.

### Memulai Patroli

Pada terminal baru:

```bash
source /opt/ros/noetic/setup.bash
source ~/catkin_ws/devel/setup.bash

rosservice call /start_patrol "start: true"
```

---

## 9. Penggunaan AI

AI digunakan sebagai alat bantu pembelajaran, diskusi teknis, debugging, pengembangan kode, dan penyusunan dokumentasi.

Implementasi sistem dijalankan dan diuji oleh mahasiswa pada lingkungan simulasi ROS Noetic dan Gazebo.

---

## 10. Informasi Proyek

| Informasi | Keterangan |
|---|---|
| Proyek | Robot Patroli Otonom TurtleBot3 |
| Mata Kuliah | Sistem Robot Otonom |
| Platform | ROS 1 Noetic |
| Robot | TurtleBot3 Burger |
| Simulator | Gazebo |
| Repository | [EAS_SRO](https://github.com/dims-0222/EAS_SRO) |

---

**Evaluasi Akhir Semester — Sistem Robot Otonom**
