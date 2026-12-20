# EAS Sistem Robot Otonom
## Robot Patroli Otonom TurtleBot3

Repository ini berisi dokumentasi, konfigurasi, source code, dan hasil eksperimen Evaluasi Akhir Semester (EAS) mata kuliah Sistem Robot Otonom.

Proyek ini menggunakan TurtleBot3 Burger pada lingkungan simulasi Gazebo dengan ROS 1 Noetic. Tujuan akhirnya adalah mengembangkan sistem robot patroli otonom yang mampu melakukan pemetaan lingkungan, lokalisasi, navigasi, serta menjalankan misi patroli secara berurutan.

## 1. Lingkungan Pengembangan

| Komponen | Versi/Konfigurasi |
|---|---|
| Operating System | Ubuntu 20.04 |
| ROS Distribution | ROS Noetic |
| Robot | TurtleBot3 Burger |
| Simulator | Gazebo |
| SLAM | GMapping |
| Navigation | AMCL dan Move Base |
| World | turtlebot3_house |

## 2. Fitur dan Tahapan Proyek

Proyek dikembangkan melalui beberapa tahapan:

1. **Arsitektur Sistem:** Perancangan sistem Sense–Think–Act dan komunikasi antarnode ROS.
2. **Implementasi Perangkat Lunak:** Pengembangan package ROS khusus untuk mengelola misi patroli.
3. **Pemetaan Lingkungan:** Pembuatan peta menggunakan GMapping dan sensor LiDAR.
4. **Navigasi dan Patroli Otonom:** Pengembangan sistem navigasi untuk mengunjungi titik-titik patroli dan kembali ke titik awal.
5. **Analisis Pose dan Transformasi:** Pengolahan data odometri, pose, dan transformasi koordinat.

Status implementasi setiap tahapan akan diperbarui seiring perkembangan proyek.

## 3. Hasil Pemetaan (SLAM)

Pemetaan dilakukan pada lingkungan simulasi `turtlebot3_house` menggunakan algoritma GMapping.

Parameter peta:
- Resolution: 0.05 meter/pixel.
- Width: 384 cells.
- Height: 384 cells.
- Ukuran grid: 19.2 × 19.2 meter.
- Map format: Occupancy Grid.

### Dokumentasi Gazebo

![Gazebo Simulation](gazeboss.png)

### Dokumentasi RViz

![RViz SLAM](srivss.png)

### File Hasil Pemetaan

| File | Keterangan |
|---|---|
| `map.pgm` | Representasi visual peta hasil SLAM |
| `map.yaml` | Metadata dan konfigurasi peta |
| `mapping.bag` | Rekaman data eksperimen pemetaan |

## 4. Struktur Repository

```text
EAS_SRO/
├── README.md
├── gazeboss.png
├── srivss.png
├── map.pgm
├── map.yaml
├── mapping.bag
└── eas_<NRP>/
    ├── launch/
    ├── src/
    ├── msg/
    ├── srv/
    ├── config/
    ├── CMakeLists.txt
    └── package.xml
```

## 5. Menjalankan Simulasi

Atur model TurtleBot3:

```bash
export TURTLEBOT3_MODEL=burger
```

Jalankan Gazebo:

```bash
roslaunch turtlebot3_gazebo turtlebot3_house.launch
```

Jalankan SLAM GMapping pada terminal lain:

```bash
roslaunch turtlebot3_slam turtlebot3_slam.launch slam_methods:=gmapping
```

Jalankan teleoperation untuk proses pemetaan:

```bash
rosrun turtlebot3_teleop turtlebot3_teleop_key
```

Simpan peta:

```bash
rosrun map_server map_saver -f map
```

## 6. Pengembangan Package

Package `eas_<NRP>` dirancang untuk mengintegrasikan beberapa node khusus, yaitu:

- `mission_manager`: Mengatur urutan misi patroli dan mengirimkan navigation goal melalui actionlib.
- `safety_monitor`: Memantau data LiDAR dari `/scan` dan mendeteksi kondisi penghalang.
- `metrics_monitor`: Mengumpulkan informasi dan metrik selama pelaksanaan misi.

Package juga mencakup custom message, custom service, konfigurasi titik patroli, dan launch file untuk menjalankan sistem.

**Catatan:** Fitur dan source code akan didokumentasikan sesuai implementasi dan hasil pengujian aktual.

## 7. Informasi Pengumpulan

- Repository: EAS_SRO
- Platform: ROS 1 Noetic
- Robot: TurtleBot3 Burger
- Mata Kuliah: Sistem Robot Otonom

## 8. Penggunaan AI

AI digunakan sebagai alat bantu dalam proses pembelajaran, penyusunan dokumentasi, dan pengembangan kode. Seluruh implementasi dan pengujian sistem dilakukan serta diverifikasi oleh mahasiswa.

---
**Evaluasi Akhir Semester — Sistem Robot Otonom**
