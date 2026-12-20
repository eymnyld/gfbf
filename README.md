# gfbf

Türkçe · [English](README.en.md)

Python 3.11 ve üzeriyle çalışan günlük WhatsApp mesaj zamanlayıcısı. Örnek
yapılandırma Türkiye saatiyle her gün 10.00'da bir şablon mesajı gönderir.

[Kurulum sitesi ve demo](https://gfbf.vercel.app/) · [PyPI](https://pypi.org/project/gfbf/)

## Kurulum

PyPI’dan kurmak için terminalde çalıştır.

```sh
pip3 install gfbf
```

Kurulumda dondurma mesajını görmek için [kurucu arşivini](https://gfbf.vercel.app/assets/gfbf-kurucu.zip) aç, `gfbf` klasörüne gir ve çalıştır.

```sh
python3 install.py
```

Kurucu bu klasörde bir `.venv` oluşturur ve paket kurulduğunda
`just offer ice cream` yazdırır. Windows'ta komut `py install.py` şeklindedir.
Standart pip kurulumu da desteklenir. Kurulum mesajını `install.py` yazdırır.

## WhatsApp ayarları

Meta geliştirici panelindeki WhatsApp API kurulumundan bir WhatsApp Business
gönderici numarası, telefon numarası kimliği ve mesaj göndermeye yetkili erişim
belirteci edin. `gfbf.toml` dosyasındaki örnek telefon kimliğini ve alıcı
numarasını değiştir. Gerekirse `api_version` alanını uygulamanın kullandığı
Graph API sürümüyle güncelle. [Meta kurulum belgeleri](https://developers.facebook.com/documentation/business-messaging/whatsapp/overview/)

İlk denemede Meta'nın `hello_world` örneğini ve panelde kayıtlı test alıcısını
kullanabilirsin. Kendi mesajın için WhatsApp Manager'da onaylanmış şablonunun
adını ve dilini gir. Şablonda `{{1}}` gibi sıralı metin alanları varsa
`body_parameters = ["Ayşe"]` satırını ekle. Her günlük mesaj için benzersiz bir
`id` ile yeni bir `[[jobs]]` bölümü ekleyebilirsin.
[Meta şablon gönderme örneği](https://www.postman.com/meta/whatsapp-business-platform/request/o65u5m5/send-message-template-text)

## Zamanlayıcıyı başlat

Belirteci mevcut kabuk oturumunda `GFBF_WHATSAPP_TOKEN` ortam değişkenine koy.
macOS'un varsayılan kabuğu zsh'de aşağıdaki ilk komut belirteci ekrana yazmadan
giriş alır.

```zsh
read -rs 'GFBF_WHATSAPP_TOKEN?Meta erişim belirteci: '
export GFBF_WHATSAPP_TOKEN
gfbf run gfbf.toml
```

Windows PowerShell'de aşağıdaki komutları kullan.

```powershell
$env:GFBF_WHATSAPP_TOKEN = (Get-Credential -UserName "Meta" -Message "Erişim belirtecini parola alanına yaz").GetNetworkCredential().Password
gfbf run gfbf.toml
```

`install.py` ile kurduysan macOS’ta `source .venv/bin/activate`,
Windows PowerShell’de `.venv\Scripts\Activate.ps1` ile önce sanal ortamı aç.

Terminali açık tut. Başlatma saati 10.00'u geçtiyse zamanlayıcı o günün mesajını
hemen dener. Önceki günler atlanır. Aynı işin aynı gün iki kez denenmesini
önlemek için kayıtlar ayar dosyasının yanındaki `gfbf.sqlite3` dosyasına yazılır.
Başarısız veya sonucu belirsiz bir istek o gün otomatik olarak tekrarlanmaz.
Meta'nın isteği kabul etmesi günlükte görünür. Teslimat bilgisi alınmaz.
Durdurmak için Ctrl+C kullan.

## Python içinden kullan

```python
import os

from gfbf import DailyJob, Scheduler, WhatsApp

client = WhatsApp(
    phone_number_id="123456789012345",
    token=os.environ["GFBF_WHATSAPP_TOKEN"],
    api_version="v27.0",
)
job = DailyJob(
    id="sabah",
    at="10:00",
    timezone="Europe/Istanbul",
    to="+905551234567",
    template="hello_world",
    language="en_US",
)
Scheduler(client, [job], state="gfbf.sqlite3").run_forever()
```

Kendi döngün varsa `run_pending()` ile zamanı gelen işleri bir kez kontrol
edebilirsin. Bir şablonu anında göndermek için
`client.send_template(alıcı, şablon, dil)` çağrısını kullan.

## PyPI yayını

İlk yayın için [PyPI Trusted Publishing](https://pypi.org/manage/account/publishing/)
sayfasından bir GitHub Pending Publisher ekle. Proje adı `gfbf`, GitHub depo
adı `gfbf`, workflow dosyası `publish.yml` ve ortam adı `pypi` olmalı.
**Owner** alanına GitHub deposunun sahibi olan hesap veya organizasyon adını gir.

GitHub Actions içinde **Build and publish to PyPI** akışını aç. **Run workflow**
ile `main` dalını seçip çalıştır. Akış önce wheel ve kaynak arşivini oluşturur,
ardından ikisini de PyPI'ye yükler. GitHub'a yapılan normal push ve pull
request'ler sadece paketi derleyip kontrol eder. Yeni yayınlar için
`pyproject.toml` içindeki sürümü artır.

İlk yayın tamamlandıktan sonra `python -m pip install gfbf` ile kurulabilir.
Kurulum mesajını görmek için yukarıdaki `install.py` adımını kullan.

## 🍨 Dondurmacının arka masası

**G**ünaydın mesajı 10.00’da.\
**F**ıstıklı külah BF’ye.\
**B**ir de çilekli, GF’ye.\
**F**aturayı PyPI’ya yazın.

<details>
<summary>💌 GF’nin BF’ye bıraktığı not</summary>

`10:00` hatırlatma saati. Saati ve dakikayı aynı yap da [demoda](https://gfbf.vercel.app/#demo) ayna saatine bak. Ben söylemiş olmayayım.

</details>

<details>
<summary>🧾 Dondurmacının fişi</summary>

```text
1 × çilekli külah     GF
1 × fıstıklı külah    BF
1 × dört harf         PyPI
-------------------------
TOPLAM                gfbf
```

<details>
<summary>Fişin arkası 🍒</summary>

> İlişki durumumuz: `paired`.\
> Külah paylaşma durumumuz: `permission denied`.

Arka kapıdaki parolanın `pip install` sonrasına yazılan dört harf olduğu söyleniyor.

</details>
</details>

<details>
<summary>🕹️ Çekmeceden çıkan tuş dizisi</summary>

`↑ ↑ ↓ ↓ ← → ← → B A`\
Dokunmatik ekrandaysan [sitenin](https://gfbf.vercel.app/) arka kapısına `konami` yaz.

</details>

<!--
GF: İsim hâlâ boş mu?
BF: Artık değil.
Günlük özel: just offer ice cream.
Son not: Külahların ikisi de seçilince üçüncü bir şey olur.
-->
