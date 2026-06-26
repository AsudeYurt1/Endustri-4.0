# Endüstri 4.0 Operatör Güvenliği ve Dikkat Takibi Prototipi

## Proje Hakkında

Bu proje, Endüstri 4.0 kapsamında operatör güvenliğini artırmak amacıyla geliştirilmiş gerçek zamanlı bir görüntü işleme ve yapay zekâ uygulamasıdır.

Sistem, bilgisayar kamerasından alınan görüntüleri analiz ederek operatörün dikkat durumunu ve sigara kullanımını tespit eder. Elde edilen bilgiler kullanılarak risk skoru oluşturulur ve sonuçlar dashboard üzerinden görüntülenir.

---

## Proje Yapısı

```text
endustri_4.0_project/
│
├── main.py
├── sonHali.py
├── dashboard.py
├── cigarette_model.pt
├── operator_log.csv
├── requirements.txt
└── README.md
```

### Dosyaların Görevleri

| Dosya | Açıklama |
|---------|---------|
| main.py | Kamera sistemi ve dashboard'u birlikte başlatır |
| sonHali.py | Görüntü işleme ve yapay zekâ modülü |
| dashboard.py | Streamlit dashboard |
| cigarette_model.pt | Eğitilmiş YOLO sigara tespit modeli |
| operator_log.csv | Sistem tarafından oluşturulan log kayıtları |
| requirements.txt | Gerekli Python paketleri |

---

## Sistem Mimarisi

### Dikkat Tespiti Akışı

```text
Camera
   ↓
MediaPipe FaceMesh
   ↓
Head Pose Estimation
   ↓
Pitch & Yaw Calculation
   ↓
FOCUS / DISTRACTED
```

### Sigara Tespiti Akışı

```text
Camera
   ↓
YOLO Model
   ↓
Smoking / Non-Smoking
   ↓
Risk Score Update
```

### Genel Sistem Akışı

```text
Camera Image
      ↓
Attention Analysis
      ↓
Smoking Detection
      ↓
Risk Score Calculation
      ↓
CSV Logging
      ↓
Dashboard
```

---

## Gereksinimler

- Python 3.10+
- Webcam
- İnternet bağlantısı (ilk kurulum için)

---

## Kurulum

### 1. Projeyi İndirin

ZIP dosyasını indirip bir klasöre çıkarın.

### 2. Sanal Ortam Oluşturun (Önerilir)

Conda kullanıyorsanız:

```bash
conda create -n takip python=3.10
conda activate takip
```

### 3. Proje Klasörüne Girin

```bash
cd endustri_4.0_project
```

### 4. Gerekli Paketleri Kurun

```bash
pip install -r requirements.txt
```

Bazı sistemlerde OpenCV sürüm çakışması nedeniyle bazı paketler yüklenmeyebilir. Böyle bir durumda aşağıdaki komutları ayrıca çalıştırın:

```bash
pip install ultralytics
pip install streamlit
```

---

## Kurulum Doğrulama

Kurulumun başarılı olduğunu doğrulamak için aşağıdaki komutları çalıştırın:

```bash
python -c "from ultralytics import YOLO; print('YOLO OK')"
```

Beklenen çıktı:

```text
YOLO OK
```

ve

```bash
streamlit --version
```

Bu komut Streamlit sürüm bilgisini göstermelidir.

---

## Çalıştırma

### Tüm Sistemi Başlatma

```bash
python main.py
```

Bu komut:

- Kamera analiz sistemini başlatır
- Dashboard'u başlatır
- CSV kayıtlarını oluşturur

### Sadece Kamera Sistemini Başlatma

```bash
python sonHali.py
```

### Sadece Dashboard'u Başlatma

```bash
streamlit run dashboard.py
```

Dashboard aşağıdaki adreste açılır:

```text
http://localhost:8501
```

---

## Dikkat Analizi

Sistem operatörün baş pozisyonunu kullanarak dikkat analizi yapmaktadır.

MediaPipe FaceMesh ile yüz landmark noktaları çıkarılır.

Head Pose Estimation kullanılarak:

- Pitch
- Yaw

değerleri hesaplanır.

Sonuç olarak operatör:

- FOCUS
- DISTRACTED

olarak sınıflandırılır.

---

## Sigara Tespiti

Sigara tespiti YOLO tabanlı bir yapay zekâ modeli ile gerçekleştirilmektedir.

Model:

- Smoking
- Non-Smoking

sınıflandırması yapmaktadır.

Sigara tespit edildiğinde risk skoru artırılır.

---

## Risk Skorlama

Risk skoru operatör davranışlarına göre dinamik olarak güncellenmektedir.

| Durum | Etki |
|---------|---------|
| FOCUS | Risk azaltılır |
| DISTRACTED | Risk artırılır |
| NO FACE | Risk artırılır |
| SMOKING | Risk önemli ölçüde artırılır |

Risk seviyeleri:

| Risk Skoru | Seviye |
|------------|---------|
| 0 - 29 | FOCUS |
| 30 - 69 | WARNING |
| 70+ | RISK |

---

## CSV Loglama

Sistem çalışırken otomatik olarak `operator_log.csv` dosyası oluşturulur.

Kaydedilen bilgiler:

```text
time
attention_status
smoke_status
risk_score
pitch
yaw
```

Örnek kayıt:

```csv
19:36:05,FOCUS,SIGARA YOK,0,8.5,-4.2
```

---

## Dashboard

Dashboard aşağıdaki bilgileri görüntüler:

- Toplam kayıt sayısı
- Focus sayısı
- Distracted sayısı
- Sigara olay sayısı
- Risk skoru grafikleri
- Son kayıtlar tablosu

---

## Olası Hatalar

### ultralytics bulunamadı

```text
ModuleNotFoundError: No module named 'ultralytics'
```

Çözüm:

```bash
pip install ultralytics
```

### streamlit bulunamadı

```text
No module named 'streamlit'
```

veya

```text
FileNotFoundError: streamlit
```

Çözüm:

```bash
pip install streamlit
```

---

## Projeyi Durdurma

Terminal üzerinde:

```text
CTRL + C
```

ile sistem durdurulabilir.

Alternatif olarak terminal penceresi kapatılabilir.

---

## Geliştiriciler

- Sıla Yörük
- Asude Yurt
- Ayşenur Özkaya