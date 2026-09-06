# GEOlyse Backend Issue Backlog

> Tarih: 31 Ağustos 2026  
> Kapsam: FastAPI, Prefect pipeline/worker, PostgreSQL-Alembic, LLM entegrasyonu ve operasyonel altyapı. Frontend kapsam dışıdır.

Bu doküman, depoda görünen mevcut yapıya göre hazırlanmış ürünleştirme backlog'udur. Bu bir hata listesi değildir: proje, URL/PDF keşfi, crawl, LLM değerlendirmesi, raporlama, öneri görevleri ve kalıcı pipeline-run takibi mevcut ve testli.

## Mevcut mimari

```text
Tarayıcı
  -> FastAPI (auth, projects, reports, tasks, pipeline trigger)
      -> PostgreSQL (SQLAlchemy + Alembic)
      -> Prefect deployment -> worker
          -> hedef web siteleri / PDF'ler
          -> Gemini
```

- Router'lar genel olarak ince, iş kuralları `services/api/src/*/services.py` altında.
- Kalıcı pipeline durumu `pipeline_runs` ve aşama kayıtlarıyla tutuluyor; Prefect orkestrasyonu sağlıyor.
- Crawler URL/PDF snapshot'larını, LLM ve rule-based audit sonuçlarını raporlara taşıyor.
- Test tabanı iyi durumda: 247 pytest testi geçiyor; Ruff temiz. MyPy'da bir test-tip hatası var.

## Önceliklendirme

- **Must have:** güvenli canlı kullanım ve temel ürün vaadi için zorunlu.
- **Should have:** ilk güvenli sürümün hemen ardından kalite/maliyet/operasyon etkisi yüksek.
- **Nice to have:** deneyim ve geliştirme hızını artırır, temel akışı engellemez.

## Must have

### BE-01 — Crawler için SSRF ve redirect güvenlik katmanı

**Neden:** `HTTPClient.fetch()` kullanıcı/proje kaynaklı URL'lere redirect takip ederek istek atıyor. Private/loopback/link-local IP, metadata endpoint'i veya redirect sonrası iç ağ hedefi engellenmiyor.

**Yapılacaklar:** Şema doğrulama; DNS sonrası private, loopback, link-local, multicast ve reserved IP bloklama; her redirect hedefini tekrar denetleme; port allowlist'i; DNS rebinding koruması. Reddi, gizli URL bilgisini sızdırmadan pipeline hatası olarak kaydet.

**Kabul kriterleri:** IPv4/IPv6 loopback, RFC1918, cloud metadata ve dış URL testleri; redirect bypass'ı engelli; pipeline kontrollü hatalanır.

### BE-02 — Pipeline eşzamanlılık, iptal, retry ve stale-run kurtarma

**Neden:** Aynı proje için birden fazla genel analiz tetiklenebiliyor. Sayfa analizi kontrolü DB transaction'ı dışında tetikleme yaptığı için yarış koşuluna açık. Worker/Prefect kesintisinde `QUEUED/RUNNING` kayıtları terminal olmayan durumda kalabilir. Durum makinesi `CANCELLED` destekliyor; API'de iptal/retry/watchdog yok.

**Yapılacaklar:** Proje + pipeline tipi aktif-run politikasını tanımla (reddet/coalesce/kuyruk); DB seviyesinde yarıştan koru; Prefect cancel ve API endpoint'lerini ekle; retry/resume semantiğini netleştir; reconciler ile Prefect ve `pipeline_runs` kayıtlarını eşitle.

**Kabul kriterleri:** Çift istek tek aktif çalışma üretir; iptal doğru terminal statüye gelir; worker ölümü sonrası run sonsuza kadar `RUNNING` kalmaz; idempotency testleri vardır.

### BE-03 — Prod deploy, migration ve bağımlılık sürümü güvence altına alınsın

**Neden:** API container açılışında otomatik `alembic upgrade head` çalışıyor ve DB ortak. Prefect image `2-latest`; worker açılışta deployment oluşturuyor. Bu durum migration yarışı ve sürpriz versiyon değişimi riski taşır.

**Yapılacaklar:** Migration'ı tekil kontrollü release/CI job'ına taşı; rollback runbook yaz; API/worker/Prefect sürümlerini sabitle; deployment kaydını release adımına bağla; prod health/readiness, restart policy, resource limit, log retention ve secret injection tanımla.

**Kabul kriterleri:** İki API instance migration yarışına giremez; sürümler tekrarlanabilir; başarısız migration deploy'u durdurur; prod manifestinde health ve kaynak limitleri bulunur.

### BE-04 — CI kalite kapısı ve test veritabanı izolasyonu

**Neden:** Görünen bir CI workflow yok. Uygulama DB'si ortak/hosted; migration doğrulama ve entegrasyon testleri disposable DB'de çalışmalı. Ayrıca `poetry run mypy .` bugün başarısız.

**Yapılacaklar:** PR CI'ına Ruff, MyPy, pytest, migration upgrade + `alembic check`, build ve dependency güvenlik taraması ekle. PostgreSQL service container/ephemeral DB kullan; ortak DB'ye karşı testleri engelle. Mevcut MyPy hatasını düzelt.

**Kabul kriterleri:** Temiz checkout'ta CI deterministik çalışır; test/Ruff/MyPy başarılıdır; test DB'si job sonunda silinir; kalite kapısı merge için zorunludur.

### BE-05 — Gözlemlenebilirlik, hata takibi ve alarm

**Neden:** Yapılandırılmış loglar var; request/run correlation, metrik, tracing, alarm ve operasyon dashboard'u görünmüyor. Crawl/LLM hatalarının proje, aşama, provider veya release kaynağını teşhis etmek zor.

**Yapılacaklar:** `request_id`, `pipeline_run_id`, `project_id`, Prefect run ID korelasyonu; HTTP/DB/crawl/PDF/Gemini latency-error-retry-token-cost metrikleri; exception tracker; alarm eşikleri; erişimi kısıtlı operasyon dashboard'u.

**Kabul kriterleri:** Bir API isteği pipeline sonuna kadar izlenir; başarısız run alarm üretir; LLM harcaması/hata oranı izlenir; secret loglanmaz.

### BE-06 — Veri koruma, retention ve disaster recovery

**Neden:** HTML, PDF, LLM çıktısı ve admin oturumları ortak PostgreSQL'de. Backup, saklama süresi, silme denetimi ve restore prosedürü tanımlı görünmüyor.

**Yapılacaklar:** Backup/PITR sahibi ile RPO/RTO belirle; restore tatbikatı yap; snapshot/LLM için retention job ekle; proje silme için açık onay/audit kaydı, gerektiğinde soft-delete yaklaşımı tasarla.

**Kabul kriterleri:** Restore tatbikatı kanıtlıdır; cleanup idempotenttir; silme işlemi audit trail'e yazılır; backup sorumlusu/runbook nettir.

### BE-07 — Crawler'ın güvenli ve nazik kullanım politikası

**Neden:** `respect_robots_txt` ayarı var; fakat merkezi enforcement, host başı limit ve crawl politikasının tüm akışta uygulandığı net değil. Hedef siteleri aşırı yükleme hukuki ve ürün riskidir.

**Yapılacaklar:** robots.txt cache/enforcement; host başına concurrency ve rate limit; user-agent, iletişim, opt-out, retry politikası; 429/503 exponential backoff; domain bazlı circuit breaker.

**Kabul kriterleri:** Robots disallow URL fetch edilmez; host limiti testlidir; 429 sonrası kontrollü backoff vardır; crawl kararının nedeni kayda geçer.

### BE-08 — Zamanlanmış analiz ürün kararını ve uygulamasını tamamla

**Neden:** `scan_interval_minutes` proje alanı olarak mevcut; Prefect deployment schedule listesi boş. Kullanıcı bu alanın otomatik tarama başlatmasını bekliyorsa davranış eksik.

**Yapılacaklar:** Alanın manuel mi otomatik mi olacağına karar ver. Scheduler seçilirse proje ayarından schedule create/update/delete, timezone, pause/resume, hata bildirimi ve aktif-run çakışma yönetimi ekle.

**Kabul kriterleri:** Davranış açıktır; otomatik mod interval'e uygun tek run üretir; güncelleme, pause/resume ve çakışma testlidir.

## Should have

### BE-09 — API sözleşmesi: versioning, standart hata gövdesi, UUID doğrulaması

`/api/v1`, merkezi exception handler, makine-okur hata kodları ve deprecation politikası eklenmeli. Report endpoint'leri `project_id`/`page_id` için `str` alıyor; diğer endpoint'lerle tutarlı UUID validasyonuna geçmeli.

### BE-10 — Auth ve rate-limit'i çoklu instance için sağlamlaştır

Login limiter process içinde olduğu için instance artışında etkisizleşir ve restart'ta sıfırlanır. Merkezi store, proxy güven zinciri, IP/hesap bazlı politika, session/audit görünürlüğü eklenmeli. Ürün çok kullanıcılı olacaksa tek-admin modeli yerine RBAC + tenant/project authorization ayrıca tasarlanmalı.

### BE-11 — LLM maliyet kontrolü ve kalite koruması

Proje/run başına token-bütçe limiti, maliyet tahmini, limit aşımında güvenli durdurma, prompt/model sürümü ve provider fallback eklenmeli. Offline değerlendirme dokümanındaki tamamlanmamış university comparison layer, ölçülebilir benchmark issue'suna çevrilmeli.

### BE-12 — Büyük proje performansı: DB filtre/pagination ve indexler

Görev listesi proje URL'lerini, snapshot'larını ve değerlendirme geçmişini topluca yükleyip Python'da filtreliyor. DB seviyesinde filtre/pagination, doğru indexler, `EXPLAIN` benchmark ve büyük proje yük testi gerekli.

### BE-13 — Pipeline input/output manifesti ve sürümleme

`config_snapshot` başlangıç için iyi; fakat immutable input/output manifesti, pipeline/prompt/model/crawl-policy sürümüyle birlikte saklanmalı. Böylece raporun hangi mantıkla üretildiği yeniden üretilebilir olur.

### BE-14 — Değişim algılama ve yeniden işleme politikası

Mevcut ETag/Last-Modified alanları koşullu isteklere bağlanmalı. Değişmeyen içerikte PDF/LLM tekrarını atla; değişen sayfanın eski sonuçlarını `stale` işaretle; force-run ile normal run davranışını ayır.

### BE-15 — Pipeline failure semantics ve kullanıcıya eyleme dönük hata

Her aşamanın success/partial/skipped/failed tanımı, retry sınırı ve downstream etkisi standart olmalı. `report_ready=false` durumlarında kullanıcıya neden ve güvenli tekrar deneme yolu dönmeli.

### BE-16 — Bağımlılık ve container güvenliği

Dependabot/Renovate, SBOM, SCA ve image taraması ekle. Dockerfile'ın indirdiği native binary'ler için checksum/imza doğrulaması ve non-root runtime kullanımı değerlendirilmelidir.

### BE-17 — Admin işlemleri için audit trail

Proje/crawl-config değişimi, silme, pipeline tetikleme/iptal ve öneri statüsü değişimi actor, zaman, önceki/sonraki değer ve correlation ID ile sorgulanabilir biçimde kaydedilmeli.

## Nice to have

### BE-18 — Webhook ve bildirimler

Pipeline bittiğinde, başarısız olduğunda veya maliyet limiti aşıldığında Slack/e-posta/webhook bildirimi. İmzalı payload, retry ve delivery log'u kullanılmalı.

### BE-19 — Rapor export ve paylaşılabilir snapshot

Run'a sabit PDF/CSV/JSON export; data/prompt/model sürüm meta verisi; isteğe bağlı süreli ve erişim kontrollü paylaşım linkleri.

### BE-20 — Proje bazlı kalite kuralları ve ağırlıklar

Page audit/LLM kriterlerini aç-kapat/ağırlıklandır/sürümle. Kural değişiminin eski skor geçmişine değil, açıkça tanımlanan yeni run'lara uygulanması sağlanmalı.

### BE-21 — Crawl diff ve değişiklik odaklı öneriler

İki snapshot/run arasındaki içerik, hreflang, structured data ve skor farklarını üret. Sadece yeni/kötüleşen önerileri öne çıkararak görev gürültüsünü azalt.

### BE-22 — Operasyon paneli ve self-service diagnostics

Aktif kuyruk, domain health, provider quota, başarısız URL/PDF nedenleri ve kontrollü retry için admin API/ekranı ekle. Ham hata ve secret detayları son kullanıcıya açılmamalı.

### BE-23 — Çoklu provider / model deneyi

Gemini dışı provider adapter'ları, A/B prompt/model deneyi ve kalite-maliyet karşılaştırmasını izole bir sözleşmeyle ekle. Varsayılan akış tek provider üzerinde kararlı kalmalı.

### BE-24 — Developer experience

Tek komutla disposable local PostgreSQL + Prefect, seed fixture'lar, task runner, örnek API koleksiyonu ve ADR şablonu ekle. Geliştirme ortamı ortak hosted DB'ye bağlı olmamalı.

## Önerilen teslim sırası

1. **BE-01, BE-04, BE-03:** crawler güvenliği, doğrulama ve kontrollü deploy.
2. **BE-02, BE-05:** pipeline güvenilirliği ve işletilebilirlik.
3. **BE-06, BE-07, BE-08:** veri, crawl politikası ve otomasyon.
4. **BE-09–BE-17:** API ölçeklenmesi, auth, LLM maliyeti ve denetlenebilirlik.
5. **BE-18–BE-24:** ürün farkı ve ekip verimliliği.

## Doğrulama notları

- `poetry run pytest`: **247 passed**.
- `poetry run ruff check .`: **başarılı**.
- `poetry run mypy .`: **başarısız** — `tests/pipeline/test_page_auditor.py:210` içinde `datetime | None`, `datetime` bekleyen `_add_snapshot` fonksiyonuna veriliyor.
- Çalışma ağacındaki mevcut frontend değişikliklerine dokunulmadı.
