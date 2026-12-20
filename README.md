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
