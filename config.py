from pathlib import Path

# maksimum yükleme limiti (MB)
MAX_UPLOAD_MB = 10

# Örnek veri yolları
BASE_DIR = Path(__file__).resolve().parent
SAMPLES_DIR = BASE_DIR / 'data' / 'samples'

# Varsayılan tarih kolon isim adayları (preprocess için ileri modülde kullanacağız)
DATE_CANDIDATES = ["date", "tarih", "timestamp"]
