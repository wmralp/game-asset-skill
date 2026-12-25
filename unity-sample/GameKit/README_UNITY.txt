GameKit for Unity
=================

TR
1. Bu "GameKit" klasorunu Unity projendeki Assets/ klasorunun icine surukle.
2. Unity iceri aktarirken her seyi kendisi ayarlar: malzemeler (Built-in, URP veya HDRP'ye gore;
   opak, emissive/HDR parlayan, seffaf ve additive FX malzemeleri), LOD'lu prefab'lar ve
   carpisma kutulari GameKit/Prefabs icinde hazir olur.
3. Hazir prefab'lari sahneye surukle. Tekrar kurmak icin: Tools > GameKit > Setup Assets.
   Hepsini bir sahnede gormek icin: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material = GameKit/Materials/*_skybox.
   Dokular: GameKit/Materials/<doku>_mat malzemesini zemine ver.
   Isikli prop'lar (kamp atesi, fener, mesale...) prestabinda cocuk Point Light ve
   GameKitPulse (titresim) bileseni ile gelir; FX malzemeleri (alev, hale, portal) additive cizilir.

EN
1. Drag this "GameKit" folder into your project's Assets/ folder.
2. On import Unity sets everything up: materials for Built-in, URP or HDRP (opaque, HDR emissive,
   transparent and additive FX materials), prefabs with colliders and LODGroups in GameKit/Prefabs,
   texture import settings and skybox materials.
3. Drag prefabs into the scene. Re-run any time: Tools > GameKit > Setup Assets.
   See everything in one scene: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material.
   Light props (campfire, lamps, torches...) come with a child Point Light and a GameKitPulse
   flicker component; FX materials (flames, halos, portals) are drawn additively.

Notes: 1 unit = 1 metre, pivot at the base, +Z forward. Pickups get a trigger collider and the
GameKitPickup spin/bob script. Models are vertex-deduplicated and carry LOD1/LOD2 meshes
(Models/LODs) wired into a LODGroup on the prefab. Static/environment meshes get lightmap UVs
generated at import. Using glTFast instead? Re-export with glb on and use Models/glTF.
