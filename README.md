# Sitemap Delta

Offline XML sitemap regression auditing for web developers and SEO engineers. Detect accidental URL removals before deployment, using only local files.

## Quick start

Requires Python 3; no dependencies.

```sh
python3 sitemap_delta.py old.xml new.xml
python3 sitemap_delta.py old.xml new.xml --json
python3 sitemap_delta.py --self-test
```

The report lists added and removed URLs, duplicate entries in each snapshot, lastmod changes, and unique URL counts. Exit codes: 0 means no removed URLs or new-snapshot duplicates, 1 means one of those conditions exists, and 2 means the input is invalid or unreadable.

### Example

Suppose an older sitemap contains /tools/a and /tools/b, but the new sitemap contains /tools/a and /tools/c. Sitemap Delta lists /tools/b as removed and /tools/c as added. Whether the removal was intentional is a human decision; the program makes the difference visible.

## Technical article: Sitemaps as release contracts

A sitemap is more useful than a passive list submitted to a search engine. In a release workflow, it is also a machine-readable description of the URLs a build expects to publish. Comparing successive versions reveals changes before they reach a crawler or visitor.

The correct comparison is exact rather than forgiving. A change in scheme, case or trailing slash can indicate an unintentional URL migration. Normalizing these changes away would obscure the rollout signal. A delta tool can distinguish additions, removals, repetitions and metadata changes without fetching every URL.

This approach is complementary to live site monitoring. Sitemap membership does not guarantee that a page responds successfully, is canonical, or will be indexed. A changed lastmod value also does not establish that content has changed. Both checks require independent verification. The program reads standard UTF-8 sitemap urlsets up to 50 MiB and 50,000 entries; it does not follow sitemap indexes or make network requests.

## Türkçe

Sitemap Delta, iki yerel sitemap XML dosyasını karşılaştıran bağımsız bir Python aracıdır. Yeni gelen, kaybolan ve tekrarlanan URL'leri, lastmod değişikliklerini ve benzersiz URL sayılarını raporlar.

```sh
python3 sitemap_delta.py eski.xml yeni.xml --json
python3 sitemap_delta.py --self-test
```

### Teknik makale: Sitemap bir yayın sözleşmesidir

Sitemap, arama motoruna gönderilen bir dosyadan daha fazlası olabilir. Her yazılım sürümünün yayımlamayı hedeflediği adresleri ifade eden makine tarafından okunabilir bir sözleşme olarak düşünülebilir. Yayından önce önceki ve yeni sitemap dosyalarını karşılaştırmak, yanlışlıkla kaybolan sayfaların fark edilmesini sağlar.

Adresleri otomatik normalleştirmemek önemlidir: protokol, büyük-küçük harf veya sondaki eğik çizginin değişmesi bir URL geçişine işaret edebilir. Bunları görünmez kılmak yerine ayrı adresler olarak raporlarız. Bununla birlikte sitemap'te bulunmak, bir sayfanın başarılı HTTP yanıtı verdiğini veya indeksleneceğini garanti etmez. Araç canlı tarama yapmaz, sitemap index dosyalarını takip etmez ve lastmod değişikliklerini içerik doğrulaması olarak yorumlamaz.

## Tests and license

Six built-in unit tests cover additions/removals, metadata changes, duplicates, invalid protocols, DTD rejection and sitemap index rejection. Run with --self-test.

MIT — see [LICENSE](LICENSE).

## Maintainer / Proje sahibi

**Murat Sönmez — Toolivoz founder / Toolivoz kurucusu**

- [GitHub](https://github.com/muroo09)
- [Toolivoz](https://toolivoz.com)
