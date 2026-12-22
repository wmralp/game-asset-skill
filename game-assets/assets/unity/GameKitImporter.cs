// GameKit Unity importer (Editor only).
// Drop the whole "GameKit" folder anywhere under Assets/. On import this script:
//   * sets texture import types (normal maps, linear masks, sprites, sprite sheets),
//   * creates one Material per GameKit material with the right shader for the active
//     render pipeline (Built-in Standard, URP Lit or HDRP Lit),
//   * remaps every model's materials to them,
//   * builds ready prefabs (with colliders) in GameKit/Prefabs,
//   * creates texture-set materials and a skybox material.
// Re-run any time from the menu: Tools > GameKit > Setup Assets.
#if UNITY_EDITOR
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEditor.SceneManagement;

namespace GameKit.Editor
{
    [System.Serializable] public class GKMaterial { public string name; public string color; public float metallic; public float roughness = 0.8f; public string emissive; }
    [System.Serializable] public class GKModel { public string name; public string file; public string collider = "box"; public bool trigger; public bool spin; public string[] materials; }
    [System.Serializable] public class GKTexture { public string name; public string folder; }
    [System.Serializable] public class GKSprite { public string name; public string file; public int frame_w; public int frame_h; public int count; }
    [System.Serializable] public class GKSky { public string name; public string file; }
    [System.Serializable] public class GKManifest
    {
        public string palette; public float pixels_per_unit = 100f;
        public GKMaterial[] materials; public GKModel[] models; public GKTexture[] textures; public GKSprite[] sprites; public GKSky[] skyboxes;
    }

    public class GameKitImporter : AssetPostprocessor
    {
        const string ManifestName = "gamekit_unity.json";

        static string Root(string assetPath)
        {
            string p = assetPath.Replace('\\', '/');
            int i = p.IndexOf("/GameKit/");
            return i < 0 ? null : p.Substring(0, i + "/GameKit".Length);
        }

        static GKManifest LoadManifest(string root)
        {
            string path = root + "/" + ManifestName;
            if (!File.Exists(path)) return null;
            return JsonUtility.FromJson<GKManifest>(File.ReadAllText(path));
        }

        // ---------------------------------------------------------- textures
        void OnPreprocessTexture()
        {
            string root = Root(assetPath);
            if (root == null) return;
            var ti = (TextureImporter)assetImporter;
            string file = Path.GetFileNameWithoutExtension(assetPath).ToLowerInvariant();
            string rel = assetPath.Substring(root.Length).Replace('\\', '/');

            if (rel.StartsWith("/Textures/"))
            {
                ti.textureType = file.EndsWith("_normal") ? TextureImporterType.NormalMap : TextureImporterType.Default;
                bool linear = file.EndsWith("_roughness") || file.EndsWith("_ao") || file.EndsWith("_height") || file.EndsWith("_metallic");
                if (linear) ti.sRGBTexture = false;
                ti.wrapMode = TextureWrapMode.Repeat;
                ti.mipmapEnabled = true;
            }
            else if (rel.StartsWith("/Sprites/"))
            {
                var m = LoadManifest(root);
                ti.textureType = TextureImporterType.Sprite;
                ti.spritePixelsPerUnit = m != null ? m.pixels_per_unit : 100f;
                ti.alphaIsTransparency = true;
                ti.mipmapEnabled = false;
                ti.wrapMode = TextureWrapMode.Clamp;
                GKSprite s = m != null && m.sprites != null ? m.sprites.FirstOrDefault(x => x.file != null && rel.EndsWith(x.file)) : null;
                if (s != null && s.count > 1 && s.frame_w > 0)
                {
                    ti.spriteImportMode = SpriteImportMode.Multiple;
                    var metas = new SpriteMetaData[s.count];
                    for (int k = 0; k < s.count; k++)
                    {
                        metas[k] = new SpriteMetaData
                        {
                            name = s.name + "_" + k,
                            rect = new Rect(k * s.frame_w, 0, s.frame_w, s.frame_h),
                            alignment = (int)SpriteAlignment.BottomCenter,
                            pivot = new Vector2(0.5f, 0f)
                        };
                    }
                    // Set through reflection so this compiles on every Unity version; if the
                    // property is gone, slice in the Sprite Editor (Grid By Cell Size).
                    var prop = typeof(TextureImporter).GetProperty("spritesheet");
                    if (prop != null && prop.CanWrite) prop.SetValue(ti, metas, null);
                    else Debug.Log("GameKit: slice " + assetPath + " in the Sprite Editor, cell " + s.frame_w + "x" + s.frame_h);
                }
                else
                {
                    ti.spriteImportMode = SpriteImportMode.Single;
                }
            }
            else if (rel.StartsWith("/Skybox/"))
            {
                ti.textureType = TextureImporterType.Default;
                ti.wrapModeU = TextureWrapMode.Repeat;
                ti.wrapModeV = TextureWrapMode.Clamp;
                ti.mipmapEnabled = false;
                ti.maxTextureSize = 4096;
            }
        }

        // ------------------------------------------------------------ models
        void OnPreprocessModel()
        {
            if (Root(assetPath) == null) return;
            var mi = (ModelImporter)assetImporter;
            mi.globalScale = 1f;
            mi.useFileScale = true;
            mi.importCameras = false;
            mi.importLights = false;
            mi.importAnimation = false;
            mi.animationType = ModelImporterAnimationType.None;
            mi.importNormals = ModelImporterNormals.Import;
            mi.isReadable = false;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
        }

        static bool pending;

        static void OnPostprocessAllAssets(string[] imported, string[] deleted, string[] moved, string[] movedFrom)
        {
            if (pending) return;
            if (imported.Any(p => p.Replace('\\', '/').EndsWith("/GameKit/" + ManifestName)))
            {
                pending = true;
                EditorApplication.delayCall += () => { pending = false; SetupAll(); };
            }
        }

        // ------------------------------------------------------------- setup
        [MenuItem("Tools/GameKit/Setup Assets")]
        public static void SetupAll()
        {
            string[] guids = AssetDatabase.FindAssets("gamekit_unity");
            int done = 0;
            foreach (var g in guids)
            {
                string path = AssetDatabase.GUIDToAssetPath(g);
                if (!path.EndsWith(ManifestName)) continue;
                Setup(Path.GetDirectoryName(path).Replace('\\', '/'));
                done++;
            }
            if (done == 0) Debug.LogWarning("GameKit: no " + ManifestName + " found under Assets/.");
        }

        enum Pipeline { BuiltIn, URP, HDRP }

        static Pipeline CurrentPipeline()
        {
            var rp = GraphicsSettings.currentRenderPipeline;
            if (rp == null) return Pipeline.BuiltIn;
            string n = rp.GetType().Name;
            if (n.Contains("HDRenderPipeline") || n.Contains("HighDefinition")) return Pipeline.HDRP;
            return Pipeline.URP;
        }

        static Shader LitShader(Pipeline p)
        {
            Shader s = null;
            if (p == Pipeline.URP) s = Shader.Find("Universal Render Pipeline/Lit");
            if (p == Pipeline.HDRP) s = Shader.Find("HDRP/Lit");
            return s != null ? s : Shader.Find("Standard");
        }

        static Color Hex(string hex)
        {
            Color c;
            if (!string.IsNullOrEmpty(hex) && ColorUtility.TryParseHtmlString(hex.StartsWith("#") ? hex : "#" + hex, out c)) return c;
            return Color.white;
        }

        static void SetColor(Material m, Color c)
        {
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Color")) m.SetColor("_Color", c);
        }

        static void SetSurface(Material m, float metallic, float roughness)
        {
            if (m.HasProperty("_Metallic")) m.SetFloat("_Metallic", metallic);
            float smooth = Mathf.Clamp01(1f - roughness);
            if (m.HasProperty("_Smoothness")) m.SetFloat("_Smoothness", smooth);
            if (m.HasProperty("_Glossiness")) m.SetFloat("_Glossiness", smooth);
        }

        static void SetTex(Material m, Texture t, params string[] props)
        {
            if (t == null) return;
            foreach (var p in props) if (m.HasProperty(p)) m.SetTexture(p, t);
        }

        static Material GetOrCreate(string path, Shader shader)
        {
            var mat = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (mat == null)
            {
                mat = new Material(shader);
                AssetDatabase.CreateAsset(mat, path);
            }
            else if (mat.shader != shader) mat.shader = shader;
            return mat;
        }

        static void EnsureFolder(string parent, string child)
        {
            if (!AssetDatabase.IsValidFolder(parent + "/" + child)) AssetDatabase.CreateFolder(parent, child);
        }

        public static void Setup(string root)
        {
            var man = LoadManifest(root);
            if (man == null) return;
            var pipe = CurrentPipeline();
            var lit = LitShader(pipe);
            if (lit == null) { Debug.LogError("GameKit: no lit shader found for " + pipe); return; }
            EnsureFolder(root, "Materials");
            EnsureFolder(root, "Prefabs");

            // 1. palette materials
            var mats = new Dictionary<string, Material>();
            if (man.materials != null)
            {
                foreach (var gm in man.materials)
                {
                    var mat = GetOrCreate(root + "/Materials/" + gm.name + ".mat", lit);
                    SetColor(mat, Hex(gm.color));
                    SetSurface(mat, gm.metallic, gm.roughness);
                    if (!string.IsNullOrEmpty(gm.emissive) && mat.HasProperty("_EmissionColor"))
                    {
                        mat.EnableKeyword("_EMISSION");
                        mat.SetColor("_EmissionColor", Hex(gm.emissive));
                        mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
                    }
                    EditorUtility.SetDirty(mat);
                    mats[gm.name] = mat;
                }
            }

            // 2. texture-set materials
            if (man.textures != null)
            {
                foreach (var t in man.textures)
                {
                    string f = root + "/" + t.folder + "/" + t.name;
                    var mat = GetOrCreate(root + "/Materials/" + t.name + "_mat.mat", lit);
                    SetTex(mat, AssetDatabase.LoadAssetAtPath<Texture2D>(f + "_albedo.png"), "_BaseMap", "_BaseColorMap", "_MainTex");
                    var nrm = AssetDatabase.LoadAssetAtPath<Texture2D>(f + "_normal.png");
                    SetTex(mat, nrm, "_BumpMap", "_NormalMap");
                    if (nrm != null) mat.EnableKeyword("_NORMALMAP");
                    SetTex(mat, AssetDatabase.LoadAssetAtPath<Texture2D>(f + "_ao.png"), "_OcclusionMap");
                    SetColor(mat, Color.white);
                    SetSurface(mat, 0f, 0.8f);
                    EditorUtility.SetDirty(mat);
                }
            }

            // 3. skyboxes (Skybox/Panoramic works in every pipeline that supports skyboxes)
            if (man.skyboxes != null)
            {
                var sky = Shader.Find("Skybox/Panoramic");
                foreach (var s in man.skyboxes)
                {
                    var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/" + s.file);
                    if (sky == null || tex == null) continue;
                    var mat = GetOrCreate(root + "/Materials/" + s.name + "_skybox.mat", sky);
                    mat.SetTexture("_MainTex", tex);
                    EditorUtility.SetDirty(mat);
                }
            }
            AssetDatabase.SaveAssets();

            // 4. models: remap embedded materials to ours, then build prefabs
            if (man.models != null)
            {
                foreach (var m in man.models)
                {
                    string path = root + "/" + m.file;
                    var mi = AssetImporter.GetAtPath(path) as ModelImporter;
                    if (mi == null) { Debug.LogWarning("GameKit: model not found " + path); continue; }
                    bool changed = false;
                    foreach (var sub in AssetDatabase.LoadAllAssetsAtPath(path).OfType<Material>())
                    {
                        Material target;
                        if (mats.TryGetValue(sub.name, out target))
                        {
                            mi.AddRemap(new AssetImporter.SourceAssetIdentifier(sub), target);
                            changed = true;
                        }
                    }
                    if (changed) mi.SaveAndReimport();

                    var model = AssetDatabase.LoadAssetAtPath<GameObject>(path);
                    if (model == null) continue;
                    var go = (GameObject)PrefabUtility.InstantiatePrefab(model);
                    go.name = m.name;
                    AddCollider(go, m);
                    if (m.spin && go.GetComponent<GameKit.GameKitPickup>() == null) go.AddComponent<GameKit.GameKitPickup>();
                    PrefabUtility.SaveAsPrefabAsset(go, root + "/Prefabs/" + m.name + ".prefab");
                    Object.DestroyImmediate(go);
                }
            }
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log("GameKit: set up " + (man.models != null ? man.models.Length : 0) + " models for the " + pipe + " pipeline in " + root);
        }

        [MenuItem("Tools/GameKit/Create Demo Scene")]
        public static void CreateDemoScene()
        {
            string[] guids = AssetDatabase.FindAssets("gamekit_unity");
            string root = null;
            foreach (var g in guids)
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (p.EndsWith(ManifestName)) { root = Path.GetDirectoryName(p).Replace('\\', '/'); break; }
            }
            if (root == null) { Debug.LogWarning("GameKit: no " + ManifestName + " found."); return; }
            var man = LoadManifest(root);
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            int i = 0, cols = 6;
            if (man != null && man.models != null)
            {
                foreach (var m in man.models)
                {
                    var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/Prefabs/" + m.name + ".prefab");
                    if (prefab == null) continue;
                    var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                    go.transform.position = new Vector3((i % cols) * 3f, 0f, (i / cols) * 3f);
                    i++;
                }
            }
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.position = new Vector3((cols - 1) * 1.5f, -0.01f, 3f);
            ground.transform.localScale = new Vector3(3f, 1f, 2f);
            var groundMat = AssetDatabase.LoadAssetAtPath<Material>(root + "/Materials/grass_mat.mat");
            if (groundMat != null) ground.GetComponent<MeshRenderer>().sharedMaterial = groundMat;
            if (man != null && man.skyboxes != null && man.skyboxes.Length > 0)
            {
                var sky = AssetDatabase.LoadAssetAtPath<Material>(root + "/Materials/" + man.skyboxes[0].name + "_skybox.mat");
                if (sky != null) RenderSettings.skybox = sky;
            }
            var cam = Camera.main;
            if (cam != null)
            {
                cam.transform.position = new Vector3((cols - 1) * 1.5f, 6f, -8f);
                cam.transform.LookAt(new Vector3((cols - 1) * 1.5f, 0f, 3f));
            }
            EditorSceneManager.SaveScene(scene, root + "/GameKit_Demo.unity");
            Debug.Log("GameKit: demo scene saved to " + root + "/GameKit_Demo.unity");
        }

        static void AddCollider(GameObject go, GKModel m)
        {
            if (m.collider == "none") return;
            var renderers = go.GetComponentsInChildren<MeshRenderer>();
            if (renderers.Length == 0) return;
            if (m.collider == "mesh")
            {
                foreach (var mf in go.GetComponentsInChildren<MeshFilter>())
                {
                    var mc = mf.gameObject.AddComponent<MeshCollider>();
                    mc.sharedMesh = mf.sharedMesh;
                    mc.convex = true;
                    mc.isTrigger = m.trigger;
                }
                return;
            }
            Bounds b = renderers[0].bounds;
            foreach (var r in renderers) b.Encapsulate(r.bounds);
            var bc = go.AddComponent<BoxCollider>();
            bc.center = go.transform.InverseTransformPoint(b.center);
            bc.size = b.size;
            bc.isTrigger = m.trigger;
        }
    }
}
#endif
