GameKit for Unity
=================

TR
1. Bu "GameKit" klasorunu Unity projendeki Assets/ klasorunun icine surukle.
2. Unity iceri aktarirken her seyi kendisi ayarlar: malzemeler (Built-in, URP veya HDRP'ye gore),
   prefab'lar ve carpisma kutulari GameKit/Prefabs icinde hazir olur.
3. Hazir prefab'lari sahneye surukle. Tekrar kurmak icin: Tools > GameKit > Setup Assets.
   Hepsini bir sahnede gormek icin: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material = GameKit/Materials/*_skybox.
   Dokular: GameKit/Materials/<doku>_mat malzemesini zemine ver.

EN
1. Drag this "GameKit" folder into your project's Assets/ folder.
2. On import Unity sets everything up: materials for Built-in, URP or HDRP, prefabs with colliders
   in GameKit/Prefabs, texture import settings, a skybox material.
3. Drag prefabs into the scene. Re-run any time: Tools > GameKit > Setup Assets.
   See everything in one scene: Tools > GameKit > Create Demo Scene.
   Skybox: Window > Rendering > Lighting > Environment > Skybox Material.

Notes: 1 unit = 1 metre, pivot at the base. Pickups (coin, gem, star, heart) get a trigger collider
and the GameKitPickup spin/bob script. Using glTFast instead? Export with glb on and use Models/glTF.
