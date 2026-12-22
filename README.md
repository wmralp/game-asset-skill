# Game Assets — Claude Skill

**🇹🇷 Türkçe** · [English below](#english)

Claude'a, 2D ve 3D oyunlar için **özgün, tutarlı ve oyun motoruna hazır** assetler ürettiren bir skill.
Tek bir palet ve tek bir ışık yönüyle çizdiği için bütün set aynı elden çıkmış gibi görünür.

![Örnek oyun ekranları](docs/demo-scenes.png)

## Neler üretir?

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

### 3D

![3D modeller, dokular ve skybox](docs/3d-preview.png)

| Tür | Örnekler |
|---|---|
| Low-poly modeller (`.glb` + `.obj/.mtl`) | blok, mücevher, jeton, yıldız, kalp, sandık, kasa, fıçı, kaya, çam ve yuvarlak ağaç, mantar, çit, altıgen/kare zemin karosu, birden çok modelden sahne |
| Kendi modelin | kutu, silindir, koni, küre, döndürme (lathe) ve 2D şekilden ekstrüzyonla yeni modeller |
| Dikişsiz PBR dokular | çim, kum, toprak, arnavut kaldırımı, tuğla, tahta, metal plaka, yer karosu; albedo, normal, roughness, AO, height |
| Skybox | gündüz, gün batımı, gece, şeker; 2:1 panorama ve 6 yüzlü küp |
| 3D'den sprite | izometrik karolar, 8 yönlü sprite sheet, envanter ikonları |

Modeller Y yukarı, metre biriminde ve pivotu tabanda olacak şekilde üretilir; Godot, Unreal, Blender
ve three.js `.glb`'yi doğrudan açar.

#### Unity'de kullanım (ek paket gerekmez)
1. 3D spec'e `"unity": {"pixels_per_unit": 100}` ekle (örnek: `examples/world3d.json`) ya da Claude'a
   "Unity için hazırla" de. Çıktıda `unity/GameKit/` klasörü oluşur.
2. `GameKit` klasörünü Unity projendeki `Assets/` içine sürükle.
3. Unity kurulumu kendisi yapar: Built-in, URP veya HDRP'ye uygun malzemeler, `GameKit/Prefabs` içinde
   çarpışma kutulu hazır prefab'lar, doku/sprite/skybox ayarları. Toplanabilirler (jeton, mücevher,
   yıldız, kalp) tetikleyici collider ve dönen/zıplayan küçük bir script ile gelir.
4. Hepsini görmek için **Tools > GameKit > Create Demo Scene**. Yeniden kurmak için
   **Tools > GameKit > Setup Assets**.

Hemen denemek istersen repodaki `unity-sample/GameKit` klasörünü doğrudan `Assets/` içine sürükleyebilirsin
(14 model, 2 doku, 1 skybox, 8 yönlü sandık sprite'ı).
Örnek dosyaların hepsi Khronos glTF Validator'dan hatasız geçti. Ayrıntılar:
`game-assets/references/3d-guide.md`.

### Çıktılar (2D)

Çıktılar: `@1x/@2x/@3x` PNG, Android `drawable-*dpi`, atlas (`atlas.png` + TexturePacker JSON),
animasyon sheet'leri, `manifest.json` ve koyu/açık zeminde önizleme. Unity, Godot, Phaser/Pixi,
Flutter, Android ve iOS için içe aktarma notları `game-assets/references/engine-export.md` içinde.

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

> "Neon temalı bir arcade oyunu için yuvarlak toplar ve UI seti üret, Phaser atlası da çıkar."

> "16x16 piksel sanat bir slime karakteri ve 4 kare yürüme animasyonu."

> "Godot'daki 3D platform oyunum için low-poly ağaç, kaya, sandık ve jeton modelleri, çim ve taş dokuları,
> bir de gün batımı skybox'ı hazırla."

> "Bu sandık modelini izometrik oyunum için 8 yönden sprite'a çevir."

Elle çalıştırmak istersen:
```bash
cd game-assets
python3 scripts/make_assets.py examples/puzzle_kit.json --out out/kit   # bütün seti üret
python3 scripts/check_assets.py out/kit                                 # kalite kontrolü
python3 examples/demo_scene.py out/demo.png candy                      # örnek oyun ekranı
python3 scripts/make_3d.py examples/world3d.json --out out/world3d      # 3D modeller, dokular, skybox
```
Spec dosyasının tüm seçenekleri: `game-assets/references/spec-format.md`.
Kendi paletini `game-assets/references/palettes.json` içine ekleyebilirsin.

## Klasör yapısı
```
game-assets/                 ← skill klasörünün kendisi (yüklenecek olan bu)
  SKILL.md                   ← Claude'un talimatları
  scripts/gamekit/           ← çizim kütüphanesi (Pillow + numpy)
  scripts/make_assets.py     ← JSON'dan toplu üretim
  scripts/check_assets.py    ← kırpılma, boyut uyumu vb. kontroller
  scripts/svg_to_png.py      ← SVG → PNG
  scripts/gamekit3d/         ← 3D kütüphanesi (mesh, modeller, glb/obj, doku, skybox, renderer)
  scripts/make_3d.py         ← JSON'dan 3D üretim
  assets/unity/              ← Unity editör betiği (otomatik kurulum) ve pickup betiği
  references/                ← sanat yönü, motor dışa aktarma, palet, SVG rehberi
  examples/                  ← örnek spec'ler ve demo ekran
unity-sample/GameKit/        ← Unity'ye doğrudan sürüklenebilir hazır örnek
docs/                        ← README görselleri
```

## Özgünlük
Skill yalnızca özgün görsel üretir. Belirli bir oyunun karakterlerini, logosunu, maskotunu
veya arayüzünü kopyalamaz; böyle bir istek gelirse aynı türde özgün bir tasarım önerir.

## Lisans
`LICENSE` dosyası şu an yer tutucu. Yayınlamadan önce bir lisans seç (ör. MIT, Apache-2.0).
Metinlerde kullanılan yazı tipi sistemden alınır; oyununa font gömeceksen fontun lisansına bak
(Inter, Nunito, Baloo 2, Fredoka OFL lisanslıdır).

---

## English

A Claude skill that makes **original, consistent, engine-ready 2D and 3D game assets**. 2D: puzzle
blocks and tiles, boards, collectible icons, UI kits (buttons with pressed/disabled states, panels,
bars, toggles, glyphs), backgrounds, particle/FX sprites and sheets, pixel-art sprites and app
icons. 3D: low-poly props as glTF (.glb) and OBJ, custom models from primitives, seamless PBR
texture sets, skyboxes (equirect + cube), and models rendered to isometric / 8-direction sprites.
Everything shares one palette and one light direction, is drawn supersampled for clean edges, and
is exported at @1x/@2x/@3x or Android densities with atlases (TexturePacker JSON Hash), animation
sheets, a manifest and a dark/light preview.

**Install:** Python 3.9+ with Pillow and numpy. Claude Code: copy `game-assets/` into
`~/.claude/skills/` (or a project's `.claude/skills/`). Claude.ai / desktop app: zip the
`game-assets` folder and upload it in Settings → Skills.

**Use:** just ask Claude for game art ("make a candy-style UI kit and 8 block colours for my
puzzle game, Godot export"). Or run `scripts/make_assets.py examples/puzzle_kit.json` yourself and
check results with `scripts/check_assets.py`; for 3D run `scripts/make_3d.py examples/world3d.json`.
**Unity:** the 3D example also writes `unity/GameKit/`; drag it into `Assets/` and an editor script
creates Built-in/URP/HDRP materials, prefabs with colliders and a demo scene (Tools > GameKit).
Engine notes: `references/engine-export.md` and `references/3d-guide.md`.

The skill only creates original art and will not copy existing games, characters or brands.
License: placeholder - choose one before publishing.
