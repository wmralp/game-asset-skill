# Game Assets — Claude Skill

**🇹🇷 Türkçe** · [English below](#english)

Claude'a 2D ve 3D oyunlar için **özgün, tutarlı, oyun motoruna hazır** assetler ürettiren bir skill.
Tek bir palet, tek bir ışık yönü ve türüne göre ayarlanmış bir görünüm kullandığı için bütün set
aynı elden çıkmış gibi görünür.

**Sürüm 2.2.0** · [Değişiklikler](CHANGELOG.md)

**2.3 yenilikleri:** **gerçekçi PBR görünüm** (`"style": "realistic"` ya da `--style realistic`).
Her model kendi doku atlasına malzemesine göre boyanır: ahşapta halka, lif ve budaklar parçanın
uzun eksenince akar; taş bloklar ve doğal kaya çatlakları, tuğla, yosunlu kiremit sıraları,
fırçalanmış ve paslı metal, dokuma kumaş, yaprak, toprak ve sıva. Üstüne kenar aşınması, köşelerde
kir, zemine yakın toprak, parça parça renk farkı ve gerçek ortam gölgesi (AO) eklenir. Albedo,
normal, ORM ve Unity mask haritaları yazılır; GLB tanjantlıdır, Unity'de Built-in, URP ve HDRP
malzemeleri kendiliğinden kurulur. Bilim kurgu ve makine parçaları ahşap yerine boyalı metal olur.
Hazır örnek: `examples/realistic_village.json`, rehber: [realistic.md](game-assets/references/realistic.md).

![2.3: gerçekçi PBR](docs/realistic-preview.png)

**2.2 yenilikleri:**

- **Gerçekçi oyun karakterleri:** iskeletli ve animasyonlu insan karakterler (8 tip: köylü,
  maceracı, şövalye, büyücü, korucu, haydut, asker, sporcu). Gerçek baş oranlarına göre yüz,
  kas yapısı, katmanlı kıyafetler, saç, sakal, elde silah. GLB'de Unity/Mixamo adlı 22 kemik ve
  `idle`/`walk`/`run` animasyonları, ayrıca OBJ ve sprite sayfası. Rehber:
  [characters.md](game-assets/references/characters.md).
- **İsteğe bağlı görüntü kalitesi:** `"quality": "draft" | "standard" | "high" | "ultra"` ya da
  `--quality high`. Süper örnekleme, yumuşak gölge ve ortam gölgesi (AO) kaliteyle artar.
- **Sinematik efektler:** ışık huzmeleri (`rays`), lens parlaması (`flare`), anamorfik ışık
  (`streaks`), yer sisi (`mist`), 7 film görünümü (`look`) ve kamera hareketli kısa videolar
  (`clip`: orbit, dolly, crane, push_in, reveal, timelapse).
- **Güneşe göre gerçekçi gölgeler:** `"time_of_day": 17.5` güneşi saate göre konumlar; renk
  sabah/akşam sıcak, öğlen beyaz olur; gölgeler sabah ve akşam uzun, öğlen kısa. Gölge kenarı
  gerçek güneş gibi değen yerde keskin, uzaklaştıkça yumuşak (PCSS). `clouds` bulut ayarı,
  `timelapse` güneşin gün boyu dönüşünü video yapar. Unity'de aynı güneş yolu: `GameKitSun`.
- **Yürüdüğün yere göre eğilen çimler:** `grass_patch` modeli ve Unity'de `GameKitGrassBender`.
  Oyuncuya ekleyince çimler ondan uzağa eğilir, arkasında iz bırakır ve yavaşça geri kalkar;
  rüzgârda da sallanır. URP ve Built-in için `GameKit/Grass` shader'ı kendiliğinden kurulur.
- **Oynanabilir Unity demosu:** spec'e bir karakter ve `"unity": {"playable": "hero"}` ekle
  (hazır örnek: `examples/playable_demo.json`), Unity'de **Tools > GameKit > Create Playable Demo**
  menüsünü çalıştır ve Play'e bas. WASD ile yürü, Shift ile koş, Space ile zıpla, sağ fare tuşuyla
  etrafa bak; T saati ileri alır. Karakter bekleme, yürüme ve koşma animasyonlu, ek paket gerekmez;
  çimler geçtiğin yerde eğilir, güneş 4 dakikada bir günü tamamlar.
- **Çatı boşlukları giderildi:** ev, kulübe, kuyu, ilan tahtası ve anıt mezar çatıları artık
  sırtta birleşen tek parça; çatı ile duvar arasındaki üçgen boşluklar kapandı.

Hepsini gösteren örnek: `examples/cinematic_village.json`.

![2.2: karakterler, güneş ve çimler](docs/v22-preview.png)

**2.1 yenilikleri:** **el boyaması (hand-painted) stilize 3D** görünüm. Her model, sıcak ışık / soğuk
gölge, yumuşak ton bantları, kırık kenar parlamaları ve fırça darbeleriyle boyanmış bir doku atlasına
"pişirilir"; alevler ve lambalar yine parlar. 160 prop'un hepsiyle ve her türle çalışır:
`"style": "painted"` ya da `--style painted`. Ayrıca LOD'lar için ayrı atlaslar, Unity'de Unlit
boyalı malzemeler, boyalı dokular ve tek dakikalık `tests/smoke_test.py`.

![El boyaması set](docs/hand-painted-preview.png)

**2.0 yenilikleri:** 9 oyun türü için **160 hazır low-poly 3D prop**, kendi modellerini kurabileceğin
`Kit` yapıcısı, emissive/FX modelleri (alev, hale, portal, neon), **14 ışık preset'li sinematik key-art
renderer'ı**, 16 dikişsiz PBR doku seti, 9 prosedürel skybox, otomatik LOD'lar, sprite render'ları ve
Unity'ye sürükle-bırak **`GameKit`** klasörü (prefab, LODGroup, collider, ışık, URP/HDRP/Built-in
malzemeler, demo sahnesi).

![9 türün 3D kitleri](docs/genres-overview.png)

## Neler üretir?

### 3D — tür bazlı low-poly kitler

![Showcase: Cozy Village](docs/showcase-village.png)

*`examples/showcase.json` → 27 model, 16.738 üçgen, 6 doku seti, gün batımı skybox'ı ve 3 sinematik
kare (`docs/showcase-village.png`, `showcase-hearth.png`, `showcase-farm.png`).*

| Tür | Katalog prop'u | Başlangıç kiti modeli | Varsayılan palet | Işık preset'i | Skybox | Oynatma rehberi | Başlangıç spec'i |
|---|---|---|---|---|---|---|---|
| Classic (genel) | 14 | 18 | `candy` | `studio` | `day` | [classic.md](game-assets/references/genres/classic.md) | `examples/world3d.json` |
| Cozy | 20 | 20 | `cozy` | `golden_hour` | `sunset` | [cozy.md](game-assets/references/genres/cozy.md) | `examples/genres/cozy.json` |
| FPS | 19 | 19 | `fps` | `noon_tactical` | `day` | [fps.md](game-assets/references/genres/fps.md) | `examples/genres/fps.json` |
| RPG / MMORPG | 21 | 23 | `rpg` | `epic` | `dusk` | [rpg.md](game-assets/references/genres/rpg.md) | `examples/genres/rpg.json` |
| MOBA / Battle Royale | 17 | 21 | `moba` (BR: `br`) | `moba_arena` | `day` | [moba.md](game-assets/references/genres/moba.md) | `examples/genres/moba.json` |
| Horror & Survival | 18 | 20 | `horror` (Survival: `survival`) | `horror` | `night` | [horror.md](game-assets/references/genres/horror.md) | `examples/genres/horror.json` |
| Puzzle | 18 | 28 | `puzzle` | `puzzle_clean` | `day` | [puzzle.md](game-assets/references/genres/puzzle.md) | `examples/genres/puzzle.json` |
| Rhythm | 17 | 18 | `rhythm` | `neon` | `night_city` | [rhythm.md](game-assets/references/genres/rhythm.md) | `examples/genres/rhythm.json` |
| Party / Social Deduction | 16 | 18 | `party` | `party_bright` | `day` | [party.md](game-assets/references/genres/party.md) | `examples/genres/party.json` |

Her türün rehberi; oyunun kamerasını, prop sözlüğünü (bütçe ve collider'larıyla), türü tür yapan
sessiz kuralları, sahne kurma tariflerini ve teknik önerileri içerir. Tüm prop listesi:
[prop-catalog.md](game-assets/references/prop-catalog.md).

<details>
<summary><b>161 propun tamamı — katalog sayfası (büyük görsel)</b></summary>

![Prop kataloğu](docs/prop-catalog-overview.png)

</details>

| Tür | Örnekler |
|---|---|
| Low-poly modeller (`.glb` + `.obj/.mtl`) | 161 prop: ev, kulübe, kule, kuyu, kamp ateşi, fener, fıçı, sandık, kale, çeşme, tüfekler, barikat, drone, moba kulesi, nexus kristali, mezar taşı, `vault_door`, `ritual_altar`, `dead_tree`, tetromino, `pipe_tile`, lazer yayıcı, sahne truss'u, hoparlör, DJ masası, toplantı masası, oylama kabini, piñata, konfeti topu, jeton, elmas, yıldız, kalp... |
| Kendi modelin | 15 primitif (kutu, silindir, koni, lathe, extrude, küre, kapsül, torus, tube, wedge, merdiven...), 7 outline yardımcısı ve `Kit` parça listesi |
| Emissive & FX modelleri | parlayan pencere/göz/ekran/neon, 3 katmanlı alev (`add_flame`), hale (`add_halo`), portal/rün/ışın kartları (`k.fx`) — gerçek malzemelerle, her motorda çalışır |
| Otomatik optimizasyon | vertex kaynaklı LOD1/LOD2 (küçük prop'lar otomatik atlanır), tekilleştirilmiş vertex'ler, mümkünse 16-bit indeksler, paylaşılan malzeme adları, `mode: "palette"` ile prop başına tek draw call |
| Dikişsiz PBR dokular (16 set) | çim, kum, toprak, arnavut kaldırımı, tuğla, tahta, metal plaka, yer karosu, çatı kiremidi, ağaç kabuğu, yosunlu taş, beton, pas, kumaş, hex zemin, asfalt — albedo, normal, roughness, AO, height (+ `metal_plate` ve `rust` için metallic) |
| Skybox (9 preset) | gündüz, gün batımı, gece, şeker, alacakaranlık, korku, gece şehri, neon, sabah; 2:1 equirect ve 6 yüzlü küp |
| 3D'den sprite | izometrik karolar, 4/8 yönlü sprite sheet'ler, envanter ikonları (şeffaf, dış çizgili) |
| Sinematik key art | 14 ışık preset'i (studio, golden_hour, cozy, neon, horror, epic, moonlight, dusk, noon_tactical, moba_arena, puzzle_clean, party_bright, night_city, toybox) + bloom, DOF, film greni, letterbox, parçacıklar, gölge, FX |

Modeller Y yukarı, metre biriminde, pivotu tabanda ve önü +Z olacak şekilde üretilir; Godot, Unreal,
Blender ve three.js `.glb`'yi doğrudan açar.

![Sinematik preset'ler](docs/cinematic-presets.png)

*Aynı kamp ateşi modeli, 14 sinematik preset ile — `docs/cinematic-presets.png`.*

| | |
|---|---|
| ![Showcase ocak](docs/showcase-hearth.png) | ![Showcase çiftlik](docs/showcase-farm.png) |

### El boyaması stilize 3D (2.1)

- **Açma:** spec'e `"style": "painted"` ekle, komut satırında `--style painted` kullan ya da tek
  modelde `{"prop": "crate", "style": "painted"}` yaz. Hazır örnek: `examples/painted_world.json`
  (16 model, LOD'lar, boyalı dokular, skybox, sprite, 2 key art, Unity klasörü).
- **Görünüm:** ışık dokunun içinde; sıcak ışık, mor-mavi gölge, 3 yumuşak ton bandı, kenarlarda
  kırık parlamalar, köşelerde koyu çizgiler, zemine doğru koyulaşma, fırça darbeleri ve hafif
  yamuk şekiller. Jeton, iksir gibi toplanabilirler düzgün kalır.
- **Parlayan parçalar korunur:** alev, hale, cam ve emissive parçalar kendi malzemeleriyle kalır,
  oyunda ve key art'ta parlamaya devam eder.
- **Dışa aktarma:** GLB'de gömülü atlas + `KHR_materials_unlit`, OBJ'de `<model>_painted.png` +
  `map_Kd`. Unity'de URP Unlit / HDRP Unlit / `Unlit/Texture` malzemesi kendiliğinden kurulur.
- Ayarlar ve motor notları: [hand-painted.md](game-assets/references/hand-painted.md).

### 3D sinematik efektler ve key art

- **Emissive malzemeler:** her parça `emissive`, `emissive_strength` (1.5-3), `alpha`, `unlit`,
  `double_sided` taşıyabilir; GLB'de `KHR_materials_emissive_strength` ve `KHR_materials_unlit` olarak
  dışa aktarılır, Unity'de HDR emission ve additive FX malzemesine dönüşür.
- **Efekt modelleri:** `add_flame` (3 katmanlı alev), `add_halo` (çapraz ışık kartları), `k.fx` ile
  portal, rün çemberi, ışın, neon, jump pad. Her prop'ta 1-2 parlama rengi kuralı.
- **Key art:** `art` girdileri tek modelden, katalog prop'undan veya `items` ile dizilmiş bir sahneden
  kamera, bloom, alan derinliği, gren, letterbox, zemin ve parçacık ayarlarıyla 1280×720 (veya
  istediğin boyutta) kare üretir — GPU, Blender veya harici araç gerekmez.

### Unity'de kullanım (ek paket gerekmez)

1. 3D spec'e `"unity": {"pixels_per_unit": 100, "ground_texture": "grass", "sky": "sky_sunset"}` ekle
   (tüm tür başlangıç spec'lerinde hazır) ya da Claude'a "Unity için hazırla" de. Çıktıda
   `unity/GameKit/` klasörü oluşur.
2. `GameKit` klasörünü Unity projendeki `Assets/` içine sürükle.
3. Unity kurulumu kendisi yapar: Built-in, URP veya HDRP'ye uygun malzemeler (opak, HDR emissive,
   cam, additive FX), `GameKit/Prefabs` içinde **LODGroup'lu, collider'lı prefab'lar**, toplanabilirler
   için tetikleyici collider + `GameKitPickup` (dönme/zıplama), ışık veren prop'lar (kamp ateşi,
   fener, şömine, neon...) için çocuk Point Light + `GameKitPulse` (titresim), doku seti
   malzemeleri (`<doku>_mat`), skybox malzemesi (`<sky>_skybox`), sprite, doku ve model import
   ayarları.
4. Hepsini görmek için **Tools > GameKit > Create Demo Scene**; yeniden kurmak için
   **Tools > GameKit > Setup Assets**.

Hemen denemek için repodaki **`unity-sample/GameKit`** klasörünü doğrudan `Assets/` içine
sürükleyebilirsin: 24 model (13.368 üçgen, 38 LOD mesh'i), 4 doku seti (512 px), gün batımı skybox'ı,
3 sprite, 161 malzeme (147 lit, 12 emissive, 2 additive FX), 3 ışıklı prop, 153 dosya, ~7.6 MB.
Örnek kit, repo kökünden `python3 game-assets/scripts/check_assets.py unity-sample --quiet`
kontrolünden 0 hata / 0 uyarı ile geçer. Ayrıntılar:
[unity-guide.md](game-assets/references/unity-guide.md).

### Çıktılar (2D)

| Tür | Örnekler |
|---|---|
| Bulmaca blokları ve karolar | parlak, jöle, düz, toon, yumuşak stiller; kare, daire, altıgen, elmas, kesme taş; neon parlama |
| Oyun tahtası | 8x8 vb. ızgara, boş hücreler |
| Toplanabilir ikonlar | yıldız, kalp, jeton, mücevher, şimşek, kalkan, taç, damla, dişli |
| Arayüz (UI) | buton (normal / basılı / pasif), yuvarlak buton, panel + başlık şeridi, ilerleme çubuğu, açma-kapama, beyaz glif ikonlar |
| Arka planlar | gradyan + desen: nokta, çizgi, ızgara, bokeh, konfeti, ışın |
| Efektler | parıltı, ışık topu, halka, konfeti, patlama animasyonu (sprite sheet) |
| Piksel sanat | metin ızgarasından sprite, otomatik dış çizgi ve gölge |
| Uygulama ikonu | Play Store 512, Android mipmap + adaptive, iOS boyutları |

Çıktılar: `@1x/@2x/@3x` PNG, Android `drawable-*dpi`, atlas (`atlas.png` + TexturePacker JSON),
animasyon sheet'leri, `manifest.json` ve koyu/açık zeminde önizleme. Unity, Godot, Phaser/Pixi,
Flutter, Android ve iOS için içe aktarma notları
[engine-export.md](game-assets/references/engine-export.md) içinde.

![Bulmaca kiti önizlemesi](docs/puzzle-kit-preview.png)

## Kurulum

Gereksinimler: Python 3.9+, `Pillow` ve `numpy` (`pip install -r requirements.txt`).
SVG'yi PNG'ye çevirmek istersen ek olarak `cairosvg` (isteğe bağlı).

**Claude Code**
```bash
# kişisel (tüm projelerde)
cp -r game-assets ~/.claude/skills/
# ya da sadece bir projede
cp -r game-assets <proje>/.claude/skills/
```

**Claude.ai / Claude masaüstü uygulaması**
`game-assets` klasörünü zip'le (zip'in içinde en üstte `game-assets/` klasörü olsun) ve
Ayarlar'daki Skills (Beceriler) bölümünden yükle.

## Kullanım

Claude'a normal şekilde iste, skill kendiliğinden devreye girer:

> "Blok bulmaca oyunum için 8 renkli blok, jeton, kalp ve yıldız ikonları, OYNA ve TEKRAR butonları,
> oyun bitti paneli ve dikey arka plan yap. Unity için @1x/@2x/@3x olsun."

> "Godot'daki 3D platform oyunum için low-poly ağaç, kaya, sandık ve jeton modelleri, çim ve taş dokuları,
> bir de gün batımı skybox'ı hazırla."

> "Cozy bir çiftlik oyunu için 20 prop'luk bir başlangıç kiti hazırla: ev, kuyu, kamp ateşi, bank,
> çit, tarla, ağaçlar... Altın saat ışığında 3 sinematik tanıtım görseli ve Unity için hazır GameKit
> klasörü olsun."

> "Nişancı FPS'im için siper, kasa, varil, drone, tüfek ve taret modelleri; beton ve metal doku setleri
> ile sert bir gündüz ışığı istiyorum."

> "MOBA oyunum için mavi/kırmızı takım kuleleri, nexus kristali, lane döşemeleri ve orman prop'ları
> üret; kuş bakışından okunaklı olsun."

> "Korku oyunum için mezarlık kiti: mezarlar, anıt mezar, ölü ağaç, mumlar, ritüel sunağı; sisli gece
> atmosferi ve ürkütücü key art."

> "Bu sandık modelini izometrik oyunum için 8 yönden sprite'a çevir."

> "RPG oyunum için el boyaması (hand-painted) stilize bir köy kiti yap: ev, kuyu, pazar tezgâhı,
> görev panosu, sandık, ağaçlar; Unity'de kullanacağım."

> "Açık dünya oyunum için gerçekçi bir şövalye ve köylü karakteri yap, yürüme ve koşma animasyonlu
> olsun; akşam güneşinde uzun gölgeli sinematik bir tanıtım görseli ve çimlerin oyuncuya göre
> eğildiği bir Unity klasörü hazırla."

Elle çalıştırmak istersen:

```bash
cd game-assets
python3 scripts/make_assets.py examples/puzzle_kit.json --out out/kit   # bütün 2D seti üret
python3 scripts/check_assets.py out/kit                                 # kalite kontrolü
python3 examples/demo_scene.py out/demo.png candy                      # örnek oyun ekranı
python3 scripts/make_3d.py examples/world3d.json --out out/world3d     # klasik 3D kit (eski örnek)
python3 scripts/make_3d.py examples/genres/cozy.json                   # tam cozy başlangıç kiti
python3 scripts/make_3d.py examples/showcase.json                      # 27 modelli tanıtım kiti
python3 scripts/make_3d.py --list                                      # 161 prop, türe göre
python3 scripts/make_3d.py --presets                                   # 14 sinematik preset + takma adlar
python3 scripts/make_3d.py examples/genres/fps.json --only fps_rifle --no-art --no-unity
python3 scripts/make_3d.py examples/painted_world.json                 # el boyaması stilize set
python3 scripts/make_3d.py examples/genres/rpg.json --style painted    # herhangi bir spec, boyalı
python3 scripts/make_3d.py examples/realistic_village.json             # gerçekçi PBR set
python3 scripts/make_3d.py examples/genres/horror.json --style realistic  # herhangi bir spec, gerçekçi
python3 scripts/make_3d.py examples/cinematic_village.json             # karakterler, güneş, efektler, video
python3 scripts/make_3d.py examples/playable_demo.json                 # Unity'de oynanabilir demo
python3 scripts/make_3d.py examples/genres/cozy.json --quality high    # daha yüksek görüntü kalitesi
python3 tests/smoke_test.py                                            # ~1 dakikalık kendi kendine test
```

Spec dosyasının tüm seçenekleri: [spec-format.md](game-assets/references/spec-format.md).
Kendi paletini [palettes.json](game-assets/references/palettes.json) içine ekleyebilirsin.
3D API ve kurallar: [3d-guide.md](game-assets/references/3d-guide.md) · süreç:
[design-process.md](game-assets/references/design-process.md) · key art:
[cinematic.md](game-assets/references/cinematic.md) · optimizasyon:
[optimization.md](game-assets/references/optimization.md).

## Klasör yapısı

```
game-assets/                     ← skill klasörünün kendisi (yüklenecek olan bu)
  SKILL.md                       ← Claude'un talimatları (2D + 3D)
  scripts/gamekit/               ← 2D çizim kütüphanesi (Pillow + numpy)
  scripts/make_assets.py         ← 2D: JSON'dan toplu üretim
  scripts/make_3d.py             ← 3D: modeller, LOD, sprite, doku, skybox, key art, Unity
  scripts/check_assets.py        ← 2D + 3D kalite kontrolleri (kırpılma, dikiş, bütçe, LOD, manifest...)
  scripts/svg_to_png.py          ← SVG → PNG
  scripts/gamekit3d/             ← 3D kütüphanesi:
    mesh.py                      ←   primitifler, Material, Mesh, outline'lar
    props.py + props_<tür>.py    ←   Kit, FX yardımcıları, 161 prop (9 tür)
    catalog.py                   ←   tür varsayılanları, bütçeler, collider'lar, meta
    export3d.py                  ←   GLB / OBJ yazıcı, LOD, palette modu, temizleme
    render.py                    ←   önizleme / izometrik / turntable sprite renderer
    textures.py                  ←   16 PBR doku seti + 9 skybox preset'i
    cinematic.py                 ←   sinematik key-art renderer'ı (14 preset)
    painted.py                   ←   el boyaması stilize bake ve boyalı dokular
    realistic.py                 ←   gerçekçi PBR bake (albedo, normal, ORM, Unity mask)
    audio.py                     ←   ayak sesi, rüzgâr, kuş ve cırcır böceği sesleri (WAV)
    unity.py                     ←   Unity "GameKit" klasörü dışa aktarıcı
  assets/unity/                  ← GameKitImporter.cs (editör) + GameKitPickup.cs + GameKitPulse.cs
  tests/smoke_test.py            ← 2D + 3D hızlı kendi kendine test (~1 dakika)
  references/                    ← 3d-guide, hand-painted, cinematic, optimization, unity-guide, design-process,
                                   art-direction, engine-export, spec-format, prop-catalog, svg-guide,
                                   palettes.json, genres/<tür>.md (9 rehber + README)
  examples/                      ← puzzle_kit.json, neon_arcade.json, demo_scene.py, world3d.json,
                                   showcase.json, painted_world.json, genres/<tür>.json (8 tam kit)
unity-sample/GameKit/            ← Unity'ye doğrudan sürüklenebilir hazır örnek (24 model)
docs/                            ← README görselleri ve tür galerisi
```

## Doğrulama

Her değişiklikten sonra hızlı kontrol: `cd game-assets && python3 tests/smoke_test.py`.

- 8 tür başlangıç kiti + showcase + `world3d` + `painted_world`: `check_assets.py` → **0 hata, 0 uyarı**.
- 228 örnek GLB (showcase, 8 tür, `world3d`, `painted_world`) Khronos glTF Validator'dan
  **0 hata / 0 uyarı** ile geçti.
- Unity C# betikleri (importer + runtime) Unity API stub'larına karşı `UNITY_EDITOR` tanımlı
  olarak `mcs` ile 0 hata derlendi. (Bu ortamda Unity editörü çalıştırılmadı; Unity içi davranış
  [unity-guide.md](game-assets/references/unity-guide.md) içinde ve `GameKit/README_UNITY.txt`'de
  anlatıldığı gibidir.)
- 2D örnekleri (`puzzle_kit.json`, `neon_arcade.json`, `demo_scene.py`) ve eski `world3d.json` spec'i
  geriye dönük uyumlu çalışır.

## Özgünlük

Skill yalnızca özgün görsel üretir. Belirli bir oyunun karakterlerini, logosunu, maskotunu,
binalarını, silahlarını veya arayüzünü kopyalamaz; böyle bir istek gelirse aynı türde özgün bir
tasarım önerir. Katalogdaki prop'lar jenerik tür sözlüğüdür (ev, kule, sandık, mezar taşı, tetromino,
hoparlör...), hiçbir oyunun veya markanın öğesi değildir.

## Lisans

`LICENSE` dosyası şu an yer tutucu. Yayınlamadan önce bir lisans seç (ör. MIT, Apache-2.0).
Metinlerde kullanılan yazı tipi sistemden alınır; oyununa font gömeceksen fontun lisansına bak
(Inter, Nunito, Baloo 2, Fredoka OFL lisanslıdır).

---

## English

A Claude skill that makes **original, consistent, engine-ready 2D and 3D game assets** with nothing
but Pillow + numpy.

**2D:** puzzle blocks and tiles, boards, collectible icons, UI kits (buttons with pressed/disabled
states, panels, bars, toggles, glyphs), backgrounds, particle/FX sprites and sheets, pixel-art
sprites and app icons — exported at @1x/@2x/@3x or Android densities with atlases (TexturePacker
JSON Hash), animation sheets, a manifest and a dark/light preview.

**Version 2.2.0** · [Changelog](CHANGELOG.md). **New in 2.2:** rigged, animated **realistic
characters** (8 archetypes, anatomy-based bodies and faces, layered outfits, Unity/Mixamo bone
names, `idle`/`walk`/`run` in GLB), optional **image quality** (`draft` to `ultra`), **cinematic
effects** (god rays, lens flare, anamorphic streaks, ground mist, 7 film looks, camera clips
including a sun **timelapse**), a **time-of-day sun with realistic contact-hardening soft
shadows** (also in Unity as `GameKitSun`), **grass that bends where the player walks** (Unity
`GameKitGrassBender` + `GameKit/Grass` shader for URP and Built-in), a **playable Unity demo**
(`"unity": {"playable": "hero"}` → **Tools > GameKit > Create Playable Demo**: walk, run and jump
through bending grass under a moving sun, no extra package) and gap-free roofs. Examples:
`examples/cinematic_village.json`, `examples/playable_demo.json`, guide: [characters.md](game-assets/references/characters.md).

**New in 2.3:** a **realistic PBR look** (`"style": "realistic"` or `--style realistic`). Every model
is baked into its own atlas with material-aware detail: wood rings, fibres and knots along each
piece, cut stone and natural rock, brick, mossy roof-tile rows, brushed and rusted metal, woven
cloth, leaves, soil and plaster, plus edge wear, grime in corners, ground dirt, colour variation and
baked ambient occlusion. Writes albedo, normal, ORM and a Unity mask map; GLBs carry tangents and the
Unity importer sets up Built-in, URP and HDRP materials. Example `examples/realistic_village.json`,
guide [realistic.md](game-assets/references/realistic.md).

**New in 2.1:** a **hand-painted stylized** 3D look
(`"style": "painted"` or `--style painted`) that bakes every prop into a painterly colour atlas
(warm light, cool shadows, soft value bands, broken edge highlights, brush strokes) while flames,
glass and lamps keep glowing; painted LODs and textures, Unity Unlit painted materials and a
one-minute `tests/smoke_test.py`. Guide: [hand-painted.md](game-assets/references/hand-painted.md).

**3D (2.0):** 160 original low-poly props across **9 genres** — cozy, FPS, RPG, MOBA / battle
royale, horror & survival, puzzle, rhythm, party / social deduction and classic — plus custom
models from 15 primitives and a `Kit` builder, emissive/FX models (flames, halos, portals, runes,
neon), optimized `.glb` / `.obj` export with automatic LODs, 16 seamless PBR texture sets,
9 procedural skyboxes, sprite renders, **cinematic key art with 14 lighting presets**, and a
drop-in **Unity `GameKit`** folder (Built-in/URP/HDRP materials, prefabs with LODGroups and
colliders, pickup/flicker scripts, skybox and demo scene).

![Genre starter kits](docs/genres-overview.png)

| Genre | Catalog props | Starter-kit models | Default palette | Preset | Skybox | Playbook | Starter spec |
|---|---|---|---|---|---|---|---|
| Classic | 14 | 18 | `candy` | `studio` | `day` | [classic.md](game-assets/references/genres/classic.md) | `examples/world3d.json` |
| Cozy | 20 | 20 | `cozy` | `golden_hour` | `sunset` | [cozy.md](game-assets/references/genres/cozy.md) | `examples/genres/cozy.json` |
| FPS | 19 | 19 | `fps` | `noon_tactical` | `day` | [fps.md](game-assets/references/genres/fps.md) | `examples/genres/fps.json` |
| RPG / MMORPG | 21 | 23 | `rpg` | `epic` | `dusk` | [rpg.md](game-assets/references/genres/rpg.md) | `examples/genres/rpg.json` |
| MOBA / Battle Royale | 17 | 21 | `moba` (BR: `br`) | `moba_arena` | `day` | [moba.md](game-assets/references/genres/moba.md) | `examples/genres/moba.json` |
| Horror & Survival | 18 | 20 | `horror` (Survival: `survival`) | `horror` | `night` | [horror.md](game-assets/references/genres/horror.md) | `examples/genres/horror.json` |
| Puzzle | 18 | 28 | `puzzle` | `puzzle_clean` | `day` | [puzzle.md](game-assets/references/genres/puzzle.md) | `examples/genres/puzzle.json` |
| Rhythm | 17 | 18 | `rhythm` | `neon` | `night_city` | [rhythm.md](game-assets/references/genres/rhythm.md) | `examples/genres/rhythm.json` |
| Party / Social Deduction | 16 | 18 | `party` | `party_bright` | `day` | [party.md](game-assets/references/genres/party.md) | `examples/genres/party.json` |

![Cinematic presets](docs/cinematic-presets.png)

**Install:** Python 3.9+ with Pillow and numpy. Claude Code: copy `game-assets/` into
`~/.claude/skills/` (or a project's `.claude/skills/`). Claude.ai / desktop app: zip the
`game-assets` folder and upload it in Settings → Skills.

**Use:** just ask Claude for game art ("make a cozy farm starter kit with key art and a Unity
folder", "a graveyard horror kit", "8 block colours for my puzzle game, Godot export"). Or run it
yourself:

```bash
cd game-assets
python3 scripts/make_assets.py examples/puzzle_kit.json --out out/kit     # 2D set
python3 scripts/make_3d.py examples/genres/cozy.json                     # full 3D starter kit
python3 scripts/make_3d.py examples/showcase.json                        # 27-model showcase
python3 scripts/make_3d.py examples/painted_world.json                   # hand-painted set
python3 scripts/make_3d.py examples/genres/rpg.json --style painted      # any spec, painted
python3 tests/smoke_test.py                                              # one-minute self-test
python3 scripts/make_3d.py --list                                        # all 161 props
python3 scripts/make_3d.py --presets                                     # 14 cinematic presets
python3 scripts/check_assets.py out/cozy --quiet                         # quality checks
```

**Unity:** every starter spec writes `unity/GameKit/`. Drag `GameKit` into `Assets/` — Unity builds
materials, prefabs (LODGroup, collider, light + `GameKitPulse`, pickup trigger + `GameKitPickup`),
texture-set materials and a skybox material automatically; **Tools > GameKit > Create Demo Scene**
shows everything, **Setup Assets** re-runs the setup. `unity-sample/GameKit` is a finished 24-model
sample to try immediately. Guide: [unity-guide.md](game-assets/references/unity-guide.md).

**Docs:** [SKILL.md](game-assets/SKILL.md) · [3d-guide.md](game-assets/references/3d-guide.md) ·
[design-process.md](game-assets/references/design-process.md) ·
[cinematic.md](game-assets/references/cinematic.md) ·
[optimization.md](game-assets/references/optimization.md) ·
[unity-guide.md](game-assets/references/unity-guide.md) ·
[engine-export.md](game-assets/references/engine-export.md) ·
[spec-format.md](game-assets/references/spec-format.md) ·
[art-direction.md](game-assets/references/art-direction.md) ·
[prop-catalog.md](game-assets/references/prop-catalog.md) ·
[genres/](game-assets/references/genres/README.md).

**Verification:** all 8 genre starter kits, the showcase, `painted_world` and the legacy `world3d`
spec pass `check_assets.py` with 0 errors / 0 warnings; 228 example GLBs pass the Khronos glTF
Validator with 0 issues; the Unity C# scripts compile with 0 errors against Unity API stubs with
`UNITY_EDITOR` defined (Unity itself was not run in the build environment). Run
`python3 tests/smoke_test.py` after any change.

The skill only creates original art and will not copy existing games, characters or brands.
License: placeholder - choose one before publishing.
