// GameKit Unity importer (Editor only).
// Drop the whole "GameKit" folder anywhere under Assets/. On import this script:
//   * sets texture import types (normal maps, linear masks, sprites, sprite sheets, skyboxes),
//   * sets model import settings (metres, imported normals, generated tangents, lightmap UVs,
//     mesh optimization, no animation/cameras/lights),
//   * creates one Material per GameKit material with the right shader for the active render
//     pipeline: Built-in Standard, URP Lit or HDRP Lit, plus additive unlit FX materials and
//     alpha-blended glass, with HDR emission (KHR emissive strength baked in),
//   * remaps every model (and every LOD mesh) to those materials,
//   * builds ready prefabs in GameKit/Prefabs: root object, LOD0 + LOD1 + LOD2 children wired
//     into a LODGroup, box / capsule / convex-hull collider, pickup trigger + spin/bob script, and a child point
//     light + flicker script for light-emitting props,
//   * creates texture-set materials (albedo + normal + AO) and skybox materials.
// Re-run any time from the menu: Tools > GameKit > Setup Assets.
#if UNITY_EDITOR
using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

namespace GameKit.Editor
{
    [Serializable]
    public class GKMaterial
    {
        public string name; public string color; public float metallic; public float roughness = 0.8f;
        public string emissive; public float emissive_strength = 1f; public float alpha = 1f;
        public bool unlit; public bool double_sided; public string kind;   // lit | emissive | glass | fx | painted
        public string texture; public bool paint_unlit;                    // painted: baked atlas next to the model
        public float blade_height;                                         // grass: tallest blade (m)
        public string normal_map; public string mask_map;                  // pbr: realistic atlas maps
    }
    [Serializable] public class GKLod { public string file; public float ratio; public int triangles; }
    [Serializable] public class GKLight { public string color; public float intensity = 1.2f; public float range = 5f; public bool flicker; }
    [Serializable]
    public class GKModel
    {
        public string name; public string file; public string collider = "box"; public bool trigger; public bool spin;
        public string category; public int triangles; public float height_m; public string[] materials;
        public GKLod[] lods; public GKLight light; public string glb;
    }
    [Serializable] public class GKTexture { public string name; public string folder; }
    [Serializable] public class GKSprite { public string name; public string file; public int frame_w; public int frame_h; public int count; }
    [Serializable] public class GKSky { public string name; public string file; }
    [Serializable] public class GKDemo { public string ground_texture; public string sky; }
    [Serializable] public class GKAnimClip { public string name; public float fps = 12f; public float speed; public string[] frames; }
    [Serializable] public class GKAnimated { public string name; public float height_m = 1.75f; public GKAnimClip[] clips; }
    [Serializable] public class GKStats { public int models; public int triangles; public int lods; public int materials; public int textures; public int skyboxes; }
    [Serializable]
    public class GKManifest
    {
        public string generator; public string title; public string genre; public string palette; public float pixels_per_unit = 100f;
        public GKMaterial[] materials; public GKModel[] models; public GKTexture[] textures; public GKSprite[] sprites;
        public GKSky[] skyboxes; public GKDemo demo; public GKStats stats;
        public GKAnimated[] animated; public string playable;
    }

    public class GameKitImporter : AssetPostprocessor
    {
        const string ManifestName = "gamekit_unity.json";

        // ------------------------------------------------------------- paths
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

            if (rel.StartsWith("/Models/") && file.EndsWith("_painted"))
            {
                // baked hand-painted atlas: colour, clamped (every triangle owns its patch), mipmapped
                ti.textureType = TextureImporterType.Default;
                ti.sRGBTexture = true;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.filterMode = FilterMode.Bilinear;
                ti.mipmapEnabled = true;
                ti.anisoLevel = 2;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
                if (ti.maxTextureSize < 2048) ti.maxTextureSize = 2048;
            }
            else if (rel.StartsWith("/Models/") && (file.EndsWith("_albedo") || file.EndsWith("_normal") || file.EndsWith("_unitymask") || file.EndsWith("_orm")))
            {
                // realistic PBR atlas maps: albedo (sRGB), normal (normal map), mask/orm (linear data)
                bool isNormal = file.EndsWith("_normal");
                ti.textureType = isNormal ? TextureImporterType.NormalMap : TextureImporterType.Default;
                ti.sRGBTexture = file.EndsWith("_albedo");
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.filterMode = FilterMode.Trilinear;
                ti.mipmapEnabled = true;
                ti.anisoLevel = 4;
                ti.textureCompression = TextureImporterCompression.CompressedHQ;
                if (ti.maxTextureSize < 2048) ti.maxTextureSize = 2048;
            }
            else if (rel.StartsWith("/Textures/"))
            {
                ti.textureType = file.EndsWith("_normal") ? TextureImporterType.NormalMap : TextureImporterType.Default;
                bool linear = file.EndsWith("_roughness") || file.EndsWith("_ao") || file.EndsWith("_height") || file.EndsWith("_metallic")
                              || file.EndsWith("_smoothness") || file.EndsWith("_mask") || file.EndsWith("_emission");
                ti.sRGBTexture = !linear && !file.EndsWith("_normal");
                ti.wrapMode = TextureWrapMode.Repeat;
                ti.mipmapEnabled = true;
                ti.anisoLevel = 4;
                if (ti.maxTextureSize < 2048) ti.maxTextureSize = 2048;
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
                ti.sRGBTexture = true;
                ti.wrapModeU = TextureWrapMode.Repeat;
                ti.wrapModeV = TextureWrapMode.Clamp;
                ti.mipmapEnabled = false;
                ti.maxTextureSize = 4096;
                ti.anisoLevel = 0;
                TrySet(ti, "npotScale", 0);   // TextureImporterNPOTScale.None
            }
        }

        // ------------------------------------------------------------ models
        static bool readableModels;

        void OnPreprocessModel()
        {
            string root = Root(assetPath);
            if (root == null) return;
            string rel = assetPath.Substring(root.Length).Replace('\\', '/');
            var mi = (ModelImporter)assetImporter;
            mi.globalScale = 1f;
            mi.useFileScale = true;
            mi.importCameras = false;
            mi.importLights = false;
            mi.importAnimation = false;
            mi.animationType = ModelImporterAnimationType.None;
            mi.importNormals = ModelImporterNormals.Import;
            mi.importTangents = ModelImporterTangents.CalculateMikk;
            // convex MeshColliders (collider = mesh / hull) need CPU-readable meshes
            mi.isReadable = readableModels && rel.StartsWith("/Models/");
            mi.autoGenerateColliders = false;
            mi.materialImportMode = ModelImporterMaterialImportMode.ImportStandard;
            TrySet(mi, "generateSecondaryUV", true);      // lightmap UVs for static sets
            TrySet(mi, "optimizeMeshPolygons", true);     // reorder triangles for GPU cache
            TrySet(mi, "optimizeMeshVertices", true);
            TrySet(mi, "weldVertices", true);
            TrySet(mi, "meshCompression", 1);             // ModelImporterMeshCompression.Medium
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

        // Hand-painted models carry their light in the texture: unlit keeps the paint as painted.
        static Shader PaintShader(Pipeline p)
        {
            Shader s = null;
            if (p == Pipeline.URP) s = Shader.Find("Universal Render Pipeline/Unlit");
            if (p == Pipeline.HDRP) s = Shader.Find("HDRP/Unlit");
            if (s == null) s = Shader.Find("Unlit/Texture");
            return s;
        }

        static Shader FxShader(Pipeline p)
        {
            Shader s = null;
            if (p == Pipeline.URP) s = Shader.Find("Universal Render Pipeline/Unlit");
            if (p == Pipeline.HDRP) s = Shader.Find("HDRP/Unlit");
            if (p == Pipeline.BuiltIn) s = Shader.Find("Legacy Shaders/Particles/Additive");
            if (s == null) s = Shader.Find("Sprites/Default");
            if (s == null) s = Shader.Find("Unlit/Transparent");
            return s;
        }

        // ------------------------------------------------- material helpers
        static Color Hex(string hex)
        {
            Color c;
            if (!string.IsNullOrEmpty(hex) && ColorUtility.TryParseHtmlString(hex.StartsWith("#") ? hex : "#" + hex, out c)) return c;
            return Color.white;
        }

        // Reflection keeps this script compiling on older Unity versions where a property
        // (or an enum type) does not exist yet.
        static bool TrySet(object o, string prop, object val)
        {
            var p = o.GetType().GetProperty(prop);
            if (p == null || !p.CanWrite) return false;
            try
            {
                if (val is int && p.PropertyType.IsEnum) val = Enum.ToObject(p.PropertyType, val);
                else if (val is int && p.PropertyType == typeof(float)) val = (float)(int)val;
                else if (val is bool && p.PropertyType == typeof(bool)) { }
                else if (!p.PropertyType.IsInstanceOfType(val)) return false;
                p.SetValue(o, val, null);
                return true;
            }
            catch { return false; }
        }

        static void SetColor(Material m, Color c)
        {
            if (m.HasProperty("_BaseColor")) m.SetColor("_BaseColor", c);
            if (m.HasProperty("_Color")) m.SetColor("_Color", c);
            if (m.HasProperty("_UnlitColor")) m.SetColor("_UnlitColor", c);
            if (m.HasProperty("_TintColor")) m.SetColor("_TintColor", c);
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

        static void SetCull(Material m, bool doubleSided)
        {
            if (m.HasProperty("_Cull")) m.SetFloat("_Cull", doubleSided ? 0f : 2f);
            if (m.HasProperty("_DoubleSidedEnable")) m.SetFloat("_DoubleSidedEnable", doubleSided ? 1f : 0f);
            m.doubleSidedGI = doubleSided;
        }

        static void SetOpaque(Material mat, Pipeline pipe, bool doubleSided)
        {
            mat.SetOverrideTag("RenderType", "Opaque");
            mat.renderQueue = -1;
            if (mat.HasProperty("_Mode"))
            {
                mat.SetFloat("_Mode", 0f);
                if (mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend", (float)BlendMode.One);
                if (mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend", (float)BlendMode.Zero);
                mat.DisableKeyword("_ALPHATEST_ON"); mat.DisableKeyword("_ALPHABLEND_ON"); mat.DisableKeyword("_ALPHAPREMULTIPLY_ON");
            }
            if (mat.HasProperty("_Surface")) mat.SetFloat("_Surface", 0f);
            if (mat.HasProperty("_SurfaceType")) mat.SetFloat("_SurfaceType", 0f);
            if (mat.HasProperty("_ZWrite")) mat.SetFloat("_ZWrite", 1f);
            mat.DisableKeyword("_SURFACE_TYPE_TRANSPARENT");
            SetCull(mat, doubleSided);
        }

        static void SetTransparent(Material mat, Pipeline pipe, bool doubleSided)
        {
            mat.SetOverrideTag("RenderType", "Transparent");
            if (mat.HasProperty("_Mode"))            // Built-in Standard, Fade mode
            {
                mat.SetFloat("_Mode", 2f);
                if (mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                if (mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                mat.EnableKeyword("_ALPHABLEND_ON");
                mat.DisableKeyword("_ALPHATEST_ON"); mat.DisableKeyword("_ALPHAPREMULTIPLY_ON");
            }
            if (mat.HasProperty("_Surface")) mat.SetFloat("_Surface", 1f);       // URP Lit
            if (pipe == Pipeline.URP)
            {
                if (mat.HasProperty("_Blend")) mat.SetFloat("_Blend", 0f);
                if (mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                if (mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
                if (mat.HasProperty("_SrcBlendAlpha")) mat.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
                if (mat.HasProperty("_DstBlendAlpha")) mat.SetFloat("_DstBlendAlpha", (float)BlendMode.OneMinusSrcAlpha);
                mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
            }
            if (pipe == Pipeline.HDRP)
            {
                if (mat.HasProperty("_SurfaceType")) mat.SetFloat("_SurfaceType", 1f);
                if (mat.HasProperty("_BlendMode")) mat.SetFloat("_BlendMode", 0f);
                if (mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                if (mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend", (float)BlendMode.OneMinusSrcAlpha);
            }
            if (mat.HasProperty("_ZWrite")) mat.SetFloat("_ZWrite", 0f);
            SetCull(mat, doubleSided);
            mat.renderQueue = (int)RenderQueue.Transparent;
        }

        static void SetEmission(Material mat, Pipeline pipe, Color em)
        {
            if (mat.HasProperty("_EmissionColor"))
            {
                mat.EnableKeyword("_EMISSION");
                mat.SetColor("_EmissionColor", em);
                mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.RealtimeEmissive;
            }
            if (mat.HasProperty("_EmissiveColor")) mat.SetColor("_EmissiveColor", em);   // HDRP Lit
        }

        static void ClearEmission(Material mat)
        {
            if (mat.HasProperty("_EmissionColor"))
            {
                mat.SetColor("_EmissionColor", Color.black);
                mat.globalIlluminationFlags = MaterialGlobalIlluminationFlags.EmissiveIsBlack;
            }
            mat.DisableKeyword("_EMISSION");
        }

        // Additive unlit FX (flames, halos, portals, neon tubes): HDR colour, SrcAlpha One, no depth write.
        static void SetupFxMaterial(Material mat, Pipeline pipe, Color col, float strength, bool doubleSided)
        {
            Color hdr = col * Mathf.Max(1f, strength) * 0.8f;
            hdr.a = col.a;
            mat.SetOverrideTag("RenderType", "Transparent");
            if (mat.HasProperty("_TintColor")) mat.SetColor("_TintColor", hdr);
            if (mat.HasProperty("_UnlitColor")) mat.SetColor("_UnlitColor", hdr);
            if (mat.HasProperty("_BaseColor")) mat.SetColor("_BaseColor", hdr);
            if (mat.HasProperty("_Color")) mat.SetColor("_Color", hdr);
            if (mat.HasProperty("_Surface")) mat.SetFloat("_Surface", 1f);
            if (pipe == Pipeline.URP)
            {
                if (mat.HasProperty("_Blend")) mat.SetFloat("_Blend", 2f);   // Additive
                if (mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                if (mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend", (float)BlendMode.One);
                if (mat.HasProperty("_SrcBlendAlpha")) mat.SetFloat("_SrcBlendAlpha", (float)BlendMode.One);
                if (mat.HasProperty("_DstBlendAlpha")) mat.SetFloat("_DstBlendAlpha", (float)BlendMode.One);
                mat.EnableKeyword("_SURFACE_TYPE_TRANSPARENT");
                mat.DisableKeyword("_ALPHATEST_ON");
            }
            if (pipe == Pipeline.HDRP)
            {
                if (mat.HasProperty("_SurfaceType")) mat.SetFloat("_SurfaceType", 1f);
                if (mat.HasProperty("_BlendMode")) mat.SetFloat("_BlendMode", 1f);   // Additive
                if (mat.HasProperty("_SrcBlend")) mat.SetFloat("_SrcBlend", (float)BlendMode.SrcAlpha);
                if (mat.HasProperty("_DstBlend")) mat.SetFloat("_DstBlend", (float)BlendMode.One);
                if (mat.HasProperty("_EmissiveColor")) mat.SetColor("_EmissiveColor", hdr);
            }
            if (mat.HasProperty("_ZWrite")) mat.SetFloat("_ZWrite", 0f);
            SetCull(mat, true);
            mat.renderQueue = (int)RenderQueue.Transparent + 10;
        }

        static void ConfigureMaterial(Material mat, Pipeline pipe, GKMaterial gm, string kind, float alpha, float estr)
        {
            Color col = Hex(gm.color);
            col.a = alpha;
            if (kind == "fx")
            {
                SetupFxMaterial(mat, pipe, col, estr, true);
                return;
            }
            SetColor(mat, col);
            SetSurface(mat, gm.metallic, gm.roughness);
            if (kind == "glass") SetTransparent(mat, pipe, gm.double_sided);
            else SetOpaque(mat, pipe, gm.double_sided);
            if (!string.IsNullOrEmpty(gm.emissive)) SetEmission(mat, pipe, Hex(gm.emissive) * Mathf.Max(1f, estr));
            else ClearEmission(mat);
        }

        static void ConfigurePainted(Material mat, Pipeline pipe, GKMaterial gm, string root)
        {
            var tex = string.IsNullOrEmpty(gm.texture) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/" + gm.texture);
            if (tex == null) Debug.LogWarning("GameKit: painted texture not found: " + gm.texture);
            SetTex(mat, tex, "_BaseMap", "_BaseColorMap", "_UnlitColorMap", "_MainTex");
            SetColor(mat, Color.white);
            SetSurface(mat, 0f, 0.9f);
            SetOpaque(mat, pipe, gm.double_sided);
            ClearEmission(mat);
        }

        // Interactive grass: install the GameKit/Grass shader written for this project's pipeline.
        // Both versions ship as .txt templates so the one that does not fit never compiles.
        static Shader GrassShader(string root, Pipeline pipe)
        {
            var existing = Shader.Find("GameKit/Grass");
            string want = pipe == Pipeline.URP ? "GameKitGrass_URP.shader.txt" : (pipe == Pipeline.BuiltIn ? "GameKitGrass_BuiltIn.shader.txt" : null);
            if (want == null)
            {
                Debug.LogWarning("GameKit: interactive grass needs the Built-in pipeline or URP; HDRP gets plain lit grass.");
                return null;
            }
            string src = root + "/Editor/ShaderTemplates/" + want;
            string dst = root + "/Shaders/GameKitGrass.shader";
            if (!File.Exists(src)) return existing;
            EnsureFolder(root, "Shaders");
            string text = File.ReadAllText(src);
            if (!File.Exists(dst) || File.ReadAllText(dst) != text)
            {
                File.WriteAllText(dst, text);
                AssetDatabase.ImportAsset(dst, ImportAssetOptions.ForceUpdate);
            }
            var sh = AssetDatabase.LoadAssetAtPath<Shader>(dst);
            return sh != null ? sh : Shader.Find("GameKit/Grass");
        }

        static void ConfigureGrass(Material mat, GKMaterial gm)
        {
            Color c = Hex(gm.color);
            float h, sat, v;
            Color.RGBToHSV(c, out h, out sat, out v);
            mat.SetColor("_BaseColor", Color.HSVToRGB(h, Mathf.Clamp01(sat * 1.05f), v * 0.62f));
            mat.SetColor("_TipColor", Color.HSVToRGB(h, Mathf.Clamp01(sat * 0.9f), Mathf.Clamp01(v * 1.18f)));
            mat.SetFloat("_BladeHeight", gm.blade_height > 0.01f ? gm.blade_height : 0.5f);
        }

        // Realistic PBR atlas: albedo + normal + one mask map (R metallic, G occlusion, A smoothness)
        // that Built-in/URP read as metallic-smoothness and occlusion and HDRP as its mask map.
        static void ConfigurePbr(Material mat, Pipeline pipe, GKMaterial gm, string root)
        {
            var alb = string.IsNullOrEmpty(gm.texture) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/" + gm.texture);
            var nrm = string.IsNullOrEmpty(gm.normal_map) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/" + gm.normal_map);
            var msk = string.IsNullOrEmpty(gm.mask_map) ? null : AssetDatabase.LoadAssetAtPath<Texture2D>(root + "/" + gm.mask_map);
            if (alb == null) Debug.LogWarning("GameKit: PBR albedo not found: " + gm.texture);
            SetColor(mat, Color.white);
            SetTex(mat, alb, "_BaseMap", "_BaseColorMap", "_MainTex");
            if (nrm != null)
            {
                SetTex(mat, nrm, "_BumpMap", "_NormalMap");
                if (mat.HasProperty("_BumpScale")) mat.SetFloat("_BumpScale", 1f);
                if (mat.HasProperty("_NormalScale")) mat.SetFloat("_NormalScale", 1f);
                mat.EnableKeyword("_NORMALMAP");
                mat.EnableKeyword("_NORMALMAP_TANGENT_SPACE");
            }
            if (msk != null)
            {
                if (pipe == Pipeline.HDRP)
                {
                    SetTex(mat, msk, "_MaskMap");
                    mat.EnableKeyword("_MASKMAP");
                    if (mat.HasProperty("_MetallicRemapMax")) mat.SetFloat("_MetallicRemapMax", 1f);
                    if (mat.HasProperty("_SmoothnessRemapMax")) mat.SetFloat("_SmoothnessRemapMax", 1f);
                    if (mat.HasProperty("_AORemapMax")) mat.SetFloat("_AORemapMax", 1f);
                }
                else
                {
                    SetTex(mat, msk, "_MetallicGlossMap");
                    SetTex(mat, msk, "_OcclusionMap");
                    mat.EnableKeyword("_METALLICGLOSSMAP");           // Built-in Standard
                    mat.EnableKeyword("_METALLICSPECGLOSSMAP");       // URP Lit
                    mat.EnableKeyword("_OCCLUSIONMAP");
                    if (mat.HasProperty("_Metallic")) mat.SetFloat("_Metallic", 1f);
                    if (mat.HasProperty("_Smoothness")) mat.SetFloat("_Smoothness", 1f);
                    if (mat.HasProperty("_GlossMapScale")) mat.SetFloat("_GlossMapScale", 1f);
                    if (mat.HasProperty("_OcclusionStrength")) mat.SetFloat("_OcclusionStrength", 1f);
                    if (mat.HasProperty("_SmoothnessTextureChannel")) mat.SetFloat("_SmoothnessTextureChannel", 0f);
                }
            }
            SetOpaque(mat, pipe, gm.double_sided);
            ClearEmission(mat);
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

        static bool RemapModel(string path, Dictionary<string, Material> mats)
        {
            var mi = AssetImporter.GetAtPath(path) as ModelImporter;
            if (mi == null) return false;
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
            return true;
        }

        public static void Setup(string root)
        {
            var man = LoadManifest(root);
            if (man == null) return;
            readableModels = man.models != null && man.models.Any(x => x.collider == "mesh" || x.collider == "hull");
            var pipe = CurrentPipeline();
            var lit = LitShader(pipe);
            if (lit == null) { Debug.LogError("GameKit: no lit shader found for " + pipe); return; }
            EnsureFolder(root, "Materials");
            EnsureFolder(root, "Prefabs");

            // 1. palette / prop materials (lit, emissive, glass, additive FX)
            var mats = new Dictionary<string, Material>();
            if (man.materials != null)
            {
                foreach (var gm in man.materials)
                {
                    float alpha = gm.alpha <= 0f ? 1f : Mathf.Clamp01(gm.alpha);
                    float estr = gm.emissive_strength <= 0f ? 1f : gm.emissive_strength;
                    string kind = gm.kind;
                    if (string.IsNullOrEmpty(kind))
                        kind = gm.unlit ? "fx" : (alpha < 0.999f ? "glass" : (!string.IsNullOrEmpty(gm.emissive) ? "emissive" : "lit"));
                    Shader sh = lit;
                    if (kind == "fx")
                    {
                        var fx = FxShader(pipe);
                        if (fx != null) sh = fx;
                    }
                    if (kind == "painted" && gm.paint_unlit)
                    {
                        var ps = PaintShader(pipe);
                        if (ps != null) sh = ps;
                    }
                    Shader grass = kind == "grass" ? GrassShader(root, pipe) : null;
                    if (grass != null) sh = grass;
                    var mat = GetOrCreate(root + "/Materials/" + gm.name + ".mat", sh);
                    if (kind == "pbr") ConfigurePbr(mat, pipe, gm, root);
                    else if (kind == "painted") ConfigurePainted(mat, pipe, gm, root);
                    else if (grass != null) ConfigureGrass(mat, gm);
                    else ConfigureMaterial(mat, pipe, gm, kind == "grass" ? "lit" : kind, alpha, estr);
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
                    SetOpaque(mat, pipe, false);
                    ClearEmission(mat);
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
                    mat.SetFloat("_Mapping", 1f);          // latitude-longitude
                    mat.SetFloat("_ImageType", 0f);
                    mat.SetFloat("_Exposure", 1.15f);
                    EditorUtility.SetDirty(mat);
                }
            }
            AssetDatabase.SaveAssets();

            // 4. models: remap embedded materials (base + LOD files) to ours, then build prefabs
            if (man.models != null)
            {
                foreach (var m in man.models)
                {
                    string path = root + "/" + m.file;
                    if (!RemapModel(path, mats)) { Debug.LogWarning("GameKit: model not found " + path); continue; }
                    if (m.lods != null) foreach (var l in m.lods) RemapModel(root + "/" + l.file, mats);
                }
                AssetDatabase.SaveAssets();
                foreach (var m in man.models) BuildPrefab(root, m);
            }

            // 5. animated characters: mesh flipbooks (idle / walk / run) -> <name>_Animated prefabs
            if (man.animated != null)
            {
                foreach (var a in man.animated)
                {
                    if (a.clips == null) continue;
                    foreach (var c in a.clips)
                        if (c.frames != null) foreach (var f in c.frames) RemapModel(root + "/" + f, mats);
                }
                AssetDatabase.SaveAssets();
                foreach (var a in man.animated) BuildAnimatedPrefab(root, a);
            }
            AssetDatabase.SaveAssets();
            AssetDatabase.Refresh();
            Debug.Log("GameKit: set up " + (man.models != null ? man.models.Length : 0) + " models for the " + pipe + " pipeline in " + root);
        }

        // ----------------------------------------------------------- prefabs
        static void BuildPrefab(string root, GKModel m)
        {
            var baseModel = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/" + m.file);
            if (baseModel == null) return;
            var rootGo = new GameObject(m.name);
            var baseInst = (GameObject)PrefabUtility.InstantiatePrefab(baseModel);
            baseInst.name = "LOD0";
            baseInst.transform.SetParent(rootGo.transform, false);

            // collider first: it is computed from the base mesh renderers only
            AddCollider(rootGo, m, baseInst);

            // point light + flicker for lamps, torches, campfires, neon...
            if (m.light != null && m.light.intensity > 0f)
            {
                Bounds b = BoundsOf(baseInst);
                var lgo = new GameObject("Light");
                lgo.transform.SetParent(rootGo.transform, false);
                lgo.transform.localPosition = b.center + Vector3.up * (b.extents.y * 0.15f);
                var pl = lgo.AddComponent<Light>();
                pl.type = LightType.Point;
                pl.color = Hex(string.IsNullOrEmpty(m.light.color) ? "#ffb464" : m.light.color);
                pl.intensity = m.light.intensity * 1.6f;
                pl.range = Mathf.Max(2f, m.light.range);
                pl.shadows = LightShadows.None;
            }
            // Flicker lives on the prefab root so it pulses both the emissive materials of the
            // model and the child light together.
            if (m.light != null && (m.light.flicker || m.light.intensity > 0f) && rootGo.GetComponent<GameKit.GameKitPulse>() == null)
            {
                var pulse = rootGo.AddComponent<GameKit.GameKitPulse>();
                if (!m.light.flicker) pulse.emissionAmount = 0.12f;
            }
            if (m.spin && rootGo.GetComponent<GameKit.GameKitPickup>() == null) rootGo.AddComponent<GameKit.GameKitPickup>();

            // LOD chain -> LODGroup (LOD0 is the full model, then LOD1, LOD2...)
            var lodObjs = new List<GameObject>();
            if (m.lods != null)
            {
                foreach (var l in m.lods)
                {
                    var lm = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/" + l.file);
                    if (lm == null) continue;
                    var li = (GameObject)PrefabUtility.InstantiatePrefab(lm);
                    li.name = "LOD" + (lodObjs.Count + 1);
                    li.transform.SetParent(rootGo.transform, false);
                    lodObjs.Add(li);
                }
            }
            if (lodObjs.Count > 0)
            {
                int n = lodObjs.Count + 1;
                var arr = new LOD[n];
                for (int i = 0; i < n; i++)
                {
                    GameObject g = i == 0 ? baseInst : lodObjs[i - 1];
                    float h = Mathf.Lerp(0.55f, 0.04f, i / (float)(n - 1));
                    arr[i] = new LOD(h, g.GetComponentsInChildren<Renderer>(true));
                }
                var lg = rootGo.AddComponent<LODGroup>();
                lg.SetLODs(arr);
                lg.RecalculateBounds();
            }
            PrefabUtility.SaveAsPrefabAsset(rootGo, root + "/Prefabs/" + m.name + ".prefab");
            UnityEngine.Object.DestroyImmediate(rootGo);
        }

        static Mesh FirstMesh(string path)
        {
            return AssetDatabase.LoadAllAssetsAtPath(path).OfType<Mesh>().FirstOrDefault();
        }

        static void BuildAnimatedPrefab(string root, GKAnimated a)
        {
            if (a.clips == null || a.clips.Length == 0) return;
            string first = null;
            foreach (var c in a.clips) if (c.frames != null && c.frames.Length > 0) { first = c.frames[0]; break; }
            if (first == null) return;
            var firstModel = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/" + first);
            if (firstModel == null) { Debug.LogWarning("GameKit: animation frames not found for " + a.name); return; }
            var srcRenderer = firstModel.GetComponentInChildren<MeshRenderer>();

            var go = new GameObject(a.name + "_Animated");
            var mf = go.AddComponent<MeshFilter>();
            var mr = go.AddComponent<MeshRenderer>();
            if (srcRenderer != null) mr.sharedMaterials = srcRenderer.sharedMaterials;
            var fb = go.AddComponent<GameKit.GameKitMeshFlipbook>();
            var list = new List<GameKit.GameKitMeshFlipbook.Clip>();
            foreach (var c in a.clips)
            {
                var clip = new GameKit.GameKitMeshFlipbook.Clip { name = c.name, fps = c.fps, speed = c.speed };
                var meshes = new List<Mesh>();
                if (c.frames != null) foreach (var f in c.frames) { var me = FirstMesh(root + "/" + f); if (me != null) meshes.Add(me); }
                clip.frames = meshes.ToArray();
                list.Add(clip);
            }
            fb.clips = list.ToArray();
            fb.current = list.Any(x => x.name == "idle") ? "idle" : list[0].name;
            var idle = list.FirstOrDefault(x => x.name == fb.current);
            if (idle != null && idle.frames.Length > 0) mf.sharedMesh = idle.frames[0];
            PrefabUtility.SaveAsPrefabAsset(go, root + "/Prefabs/" + a.name + "_Animated.prefab");
            UnityEngine.Object.DestroyImmediate(go);
        }

        static Bounds BoundsOf(GameObject go)
        {
            var renderers = go.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) return new Bounds(go.transform.position, Vector3.zero);
            Bounds b = renderers[0].bounds;
            foreach (var r in renderers) b.Encapsulate(r.bounds);
            return b;
        }

        static void AddCollider(GameObject rootGo, GKModel m, GameObject baseInst)
        {
            if (string.IsNullOrEmpty(m.collider) || m.collider == "none") return;
            if (m.collider == "mesh" || m.collider == "hull")
            {
                // convex hull per base mesh part: good for rocks, gems, fountains, vehicles and pickups
                foreach (var mf in baseInst.GetComponentsInChildren<MeshFilter>())
                {
                    if (mf.sharedMesh == null) continue;
                    var mc = mf.gameObject.AddComponent<MeshCollider>();
                    mc.sharedMesh = mf.sharedMesh;
                    mc.convex = true;
                    mc.isTrigger = m.trigger;
                }
                return;
            }
            var renderers = baseInst.GetComponentsInChildren<Renderer>();
            if (renderers.Length == 0) return;
            Bounds b = renderers[0].bounds;
            foreach (var r in renderers) b.Encapsulate(r.bounds);
            if (m.collider == "cyl" || m.collider == "capsule")
            {
                // upright capsule from the footprint radius: poles, trees, barrels, torches
                var cc = rootGo.AddComponent<CapsuleCollider>();
                cc.center = rootGo.transform.InverseTransformPoint(b.center);
                Vector3 s = b.size;
                cc.radius = Mathf.Max(0.02f, Mathf.Max(s.x, s.z) * 0.5f);
                cc.height = Mathf.Max(cc.radius * 2f, s.y);
                cc.direction = 1;
                cc.isTrigger = m.trigger;
                return;
            }
            var bc = rootGo.AddComponent<BoxCollider>();
            bc.center = rootGo.transform.InverseTransformPoint(b.center);
            bc.size = b.size;
            bc.isTrigger = m.trigger;
        }

        // -------------------------------------------------------- demo scene
        [MenuItem("Tools/GameKit/Create Demo Scene")]
        public static void CreateDemoScene()
        {
            string[] guids = AssetDatabase.FindAssets("gamekit_unity");
            string root = null;
            GKManifest man = null;
            foreach (var g in guids)
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (p.EndsWith(ManifestName)) { root = Path.GetDirectoryName(p).Replace('\\', '/'); man = LoadManifest(root); break; }
            }
            if (root == null) { Debug.LogWarning("GameKit: no " + ManifestName + " found."); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            var pipe = CurrentPipeline();
            var lit = LitShader(pipe);

            // mood lighting: warm key, cool sky ambient
            foreach (var l in UnityEngine.Object.FindObjectsOfType<Light>())
            {
                if (l.type != LightType.Directional) continue;
                l.transform.rotation = Quaternion.Euler(46f, -28f, 0f);
                l.color = new Color(1f, 0.95f, 0.88f);
                l.intensity = 1.15f;
                // the sun follows the clock: change Time Of Day on the light to move the shadows
                var sunCtl = l.gameObject.GetComponent<GameKit.GameKitSun>() ?? l.gameObject.AddComponent<GameKit.GameKitSun>();
                sunCtl.timeOfDay = 16.5f;
                sunCtl.Apply();
            }
            RenderSettings.ambientMode = AmbientMode.Trilight;
            RenderSettings.ambientSkyColor = new Color(0.62f, 0.70f, 0.84f);
            RenderSettings.ambientEquatorColor = new Color(0.50f, 0.47f, 0.44f);
            RenderSettings.ambientGroundColor = new Color(0.27f, 0.24f, 0.22f);

            int count = man.models != null ? man.models.Length : 0;
            int cols = Mathf.Max(4, Mathf.CeilToInt(Mathf.Sqrt(count * 1.7f)));
            int rows = Mathf.Max(1, Mathf.CeilToInt(count / (float)cols));
            float cell = 3.2f, rowGap = 4.0f;
            var ordered = (man.models ?? new GKModel[0]).OrderByDescending(x => x.height_m).ToList();
            float maxH = 1f;
            for (int i = 0; i < ordered.Count; i++)
            {
                var prefab = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/Prefabs/" + ordered[i].name + ".prefab");
                if (prefab == null) continue;
                var go = (GameObject)PrefabUtility.InstantiatePrefab(prefab);
                int r = i / cols, c = i % cols;
                int inRow = Mathf.Min(cols, ordered.Count - r * cols);
                float x = (c - (inRow - 1) * 0.5f) * cell;
                go.transform.position = new Vector3(x, 0f, r * rowGap);
                maxH = Mathf.Max(maxH, ordered[i].height_m);
                if (ordered[i].name.StartsWith("grass_patch"))
                {
                    // a little walker that tramples the grass in Play mode
                    var walker = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                    walker.name = "Grass Bender Demo";
                    walker.transform.localScale = new Vector3(0.35f, 0.45f, 0.35f);
                    walker.transform.position = go.transform.position + new Vector3(0f, 0.45f, 0f);
                    var col = walker.GetComponent<Collider>();
                    if (col != null) UnityEngine.Object.DestroyImmediate(col);
                    var bender = walker.AddComponent<GameKit.GameKitGrassBender>();
                    bender.footOffset = -0.45f;
                    bender.radius = 0.45f;
                    bender.demoCircleRadius = 0.6f;
                }
            }

            // ground plane with the first exported texture set (or a neutral lit material)
            float gw = cols * cell + 8f, gd = rows * rowGap + 8f;
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.position = new Vector3(0f, -0.01f, (rows - 1) * rowGap * 0.5f);
            ground.transform.localScale = new Vector3(gw / 10f, 1f, gd / 10f);
            Material groundMat = null;
            string gt = man.demo != null ? man.demo.ground_texture : null;
            if (!string.IsNullOrEmpty(gt)) groundMat = AssetDatabase.LoadAssetAtPath<Material>(root + "/Materials/" + gt + "_mat.mat");
            if (groundMat == null)
            {
                EnsureFolder(root, "Materials");
                groundMat = GetOrCreate(root + "/Materials/gk_ground.mat", lit);
                SetColor(groundMat, new Color(0.40f, 0.46f, 0.38f, 1f));
                SetSurface(groundMat, 0f, 0.85f);
                SetOpaque(groundMat, pipe, false);
                ClearEmission(groundMat);
                EditorUtility.SetDirty(groundMat);
                AssetDatabase.SaveAssets();
            }
            ground.GetComponent<MeshRenderer>().sharedMaterial = groundMat;
            GameObjectUtility.SetStaticEditorFlags(ground, StaticEditorFlags.ContributeGI);

            // skybox
            string skyName = man.demo != null ? man.demo.sky : null;
            if (string.IsNullOrEmpty(skyName) && man.skyboxes != null && man.skyboxes.Length > 0) skyName = man.skyboxes[0].name;
            if (!string.IsNullOrEmpty(skyName))
            {
                var sky = AssetDatabase.LoadAssetAtPath<Material>(root + "/Materials/" + skyName + "_skybox.mat");
                if (sky != null) RenderSettings.skybox = sky;
            }

            // camera framed on the whole grid
            var cam = Camera.main;
            if (cam == null)
            {
                var cgo = new GameObject("Main Camera");
                cgo.tag = "MainCamera";
                cam = cgo.AddComponent<Camera>();
                cgo.AddComponent<AudioListener>();
            }
            float cz = (rows - 1) * rowGap * 0.5f;
            float aspect = Mathf.Max(0.6f, (float)Screen.width / Mathf.Max(1, Screen.height));
            float halfW = cols * cell * 0.5f + 1.5f;
            float fov = cam.fieldOfView > 1f ? cam.fieldOfView : 45f;
            float dist = Mathf.Max(halfW / Mathf.Tan(fov * 0.5f * Mathf.Deg2Rad) / aspect, (rows * rowGap * 0.5f + 6f));
            float camY = Mathf.Clamp(4.5f + maxH * 0.9f + rows * 0.8f, 6f, 26f);
            cam.transform.position = new Vector3(0f, camY, cz - dist);
            cam.transform.LookAt(new Vector3(0f, 1.0f, cz));
            cam.nearClipPlane = 0.2f;
            cam.farClipPlane = Mathf.Max(200f, dist * 4f);

            EditorSceneManager.SaveScene(scene, root + "/GameKit_Demo.unity");
            Debug.Log("GameKit: demo scene saved to " + root + "/GameKit_Demo.unity");
        }

        static string FindKitRoot(out GKManifest man)
        {
            man = null;
            string best = null;
            foreach (var g in AssetDatabase.FindAssets("gamekit_unity"))
            {
                string p = AssetDatabase.GUIDToAssetPath(g);
                if (!p.EndsWith(ManifestName)) continue;
                string root = Path.GetDirectoryName(p).Replace('\\', '/');
                var m = LoadManifest(root);
                if (m == null) continue;
                bool playable = !string.IsNullOrEmpty(m.playable);
                if (best == null || (playable && string.IsNullOrEmpty(man.playable))) { best = root; man = m; }
            }
            return best;
        }

        // Walk around the kit: a controllable character on a grass field, the kit's props around it,
        // a time-of-day sun that runs a 4-minute day, and a follow camera.
        [MenuItem("Tools/GameKit/Create Playable Demo")]
        public static void CreatePlayableDemo()
        {
            GKManifest man;
            string root = FindKitRoot(out man);
            if (root == null) { Debug.LogWarning("GameKit: no " + ManifestName + " found."); return; }
            if (!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()) return;
            var scene = EditorSceneManager.NewScene(NewSceneSetup.DefaultGameObjects, NewSceneMode.Single);
            var pipe = CurrentPipeline();

            // sun
            GameKit.GameKitSun sun = null;
            foreach (var l in UnityEngine.Object.FindObjectsOfType<Light>())
            {
                if (l.type != LightType.Directional) continue;
                sun = l.gameObject.GetComponent<GameKit.GameKitSun>() ?? l.gameObject.AddComponent<GameKit.GameKitSun>();
                sun.timeOfDay = 9.5f;
                sun.dayLengthMinutes = 4f;
                sun.Apply();
            }

            // ground
            float half = 22f;
            var ground = GameObject.CreatePrimitive(PrimitiveType.Plane);
            ground.name = "Ground";
            ground.transform.localScale = new Vector3(half * 2f / 10f, 1f, half * 2f / 10f);
            Material groundMat = null;
            string gt = man.demo != null ? man.demo.ground_texture : null;
            if (!string.IsNullOrEmpty(gt)) groundMat = AssetDatabase.LoadAssetAtPath<Material>(root + "/Materials/" + gt + "_mat.mat");
            if (groundMat == null)
            {
                EnsureFolder(root, "Materials");
                groundMat = GetOrCreate(root + "/Materials/gk_ground.mat", LitShader(pipe));
                SetColor(groundMat, new Color(0.34f, 0.44f, 0.26f, 1f));
                SetSurface(groundMat, 0f, 0.9f);
                SetOpaque(groundMat, pipe, false);
                ClearEmission(groundMat);
                EditorUtility.SetDirty(groundMat);
                AssetDatabase.SaveAssets();
            }
            ground.GetComponent<MeshRenderer>().sharedMaterial = groundMat;

            // grass field (tiles of the 2 x 2 m grass_patch)
            var models = (man.models ?? new GKModel[0]).ToList();
            var grassModel = models.FirstOrDefault(x => x.name.StartsWith("grass_patch"));
            if (grassModel != null)
            {
                var gp = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/Prefabs/" + grassModel.name + ".prefab");
                var field = new GameObject("Grass Field");
                if (gp != null)
                {
                    for (int ix = -3; ix <= 3; ix++)
                        for (int iz = -3; iz <= 3; iz++)
                        {
                            var g = (GameObject)PrefabUtility.InstantiatePrefab(gp);
                            g.transform.SetParent(field.transform, false);
                            g.transform.localPosition = new Vector3(ix * 2f, 0f, iz * 2f);
                            g.transform.localRotation = Quaternion.Euler(0f, ((ix * 7 + iz * 13) % 4) * 90f, 0f);
                        }
                }
            }

            // the kit's other props in a ring around the field
            var props = models.Where(x => !x.name.StartsWith("grass_patch") && x.category != "character").OrderByDescending(x => x.height_m).ToList();
            float ring = 11f;
            for (int i = 0; i < props.Count && i < 24; i++)
            {
                var pf = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/Prefabs/" + props[i].name + ".prefab");
                if (pf == null) continue;
                var go = (GameObject)PrefabUtility.InstantiatePrefab(pf);
                float a = (i / (float)Mathf.Min(props.Count, 24)) * Mathf.PI * 2f + 0.4f;
                float r = ring + (i % 3) * 2.5f;
                go.transform.position = new Vector3(Mathf.Cos(a) * r, 0f, Mathf.Sin(a) * r);
                go.transform.rotation = Quaternion.LookRotation(-go.transform.position.normalized, Vector3.up);
            }

            // player
            var anim = man.animated != null ? man.animated.FirstOrDefault(x => x.name == man.playable) ?? man.animated.FirstOrDefault() : null;
            var player = new GameObject("Player");
            player.transform.position = new Vector3(0f, 0.05f, -1f);
            float h = anim != null ? Mathf.Max(0.8f, anim.height_m) : 1.75f;
            GameObject body = null;
            if (anim != null)
            {
                var ap = AssetDatabase.LoadAssetAtPath<GameObject>(root + "/Prefabs/" + anim.name + "_Animated.prefab");
                if (ap != null) body = (GameObject)PrefabUtility.InstantiatePrefab(ap);
            }
            if (body == null)
            {
                body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                UnityEngine.Object.DestroyImmediate(body.GetComponent<Collider>());
                body.transform.localPosition = new Vector3(0f, h * 0.5f, 0f);
                body.transform.localScale = new Vector3(0.5f, h * 0.5f, 0.5f);
                Debug.Log("GameKit: no animated character in the kit; using a capsule. Add \"unity\": {\"playable\": true} and a character to the spec.");
            }
            body.name = "Body";
            body.transform.SetParent(player.transform, false);
            var cc = player.AddComponent<CharacterController>();
            cc.height = h;
            cc.radius = Mathf.Clamp(h * 0.16f, 0.2f, 0.45f);
            cc.center = new Vector3(0f, h * 0.5f + 0.02f, 0f);
            cc.stepOffset = Mathf.Min(0.3f, h * 0.2f);
            var pc = player.AddComponent<GameKit.GameKitPlayerController>();
            var fb = player.GetComponentInChildren<GameKit.GameKitMeshFlipbook>();
            pc.flipbook = fb;
            if (anim != null && anim.clips != null)
            {
                var w = anim.clips.FirstOrDefault(c => c.name == "walk");
                var rn = anim.clips.FirstOrDefault(c => c.name == "run");
                if (w != null && w.speed > 0.1f) pc.walkSpeed = w.speed;
                if (rn != null && rn.speed > 0.1f) pc.runSpeed = rn.speed;
            }
            var bender = player.AddComponent<GameKit.GameKitGrassBender>();
            bender.radius = 0.5f;

            // camera
            var cam = Camera.main;
            if (cam == null)
            {
                var cgo = new GameObject("Main Camera");
                cgo.tag = "MainCamera";
                cam = cgo.AddComponent<Camera>();
                cgo.AddComponent<AudioListener>();
            }
            cam.nearClipPlane = 0.1f;
            cam.farClipPlane = 300f;
            cam.transform.position = player.transform.position + new Vector3(0f, 2.6f, -4.5f);
            var follow = cam.gameObject.AddComponent<GameKit.GameKitFollowCamera>();
            follow.target = player.transform;
            follow.lookHeight = h * 0.78f;
            var hud = cam.gameObject.AddComponent<GameKit.GameKitDemoHUD>();
            hud.sun = sun;
            pc.cameraTransform = cam.transform;

            // sky
            string skyName = man.demo != null ? man.demo.sky : null;
            if (string.IsNullOrEmpty(skyName) && man.skyboxes != null && man.skyboxes.Length > 0) skyName = man.skyboxes[0].name;
            if (!string.IsNullOrEmpty(skyName))
            {
                var sky = AssetDatabase.LoadAssetAtPath<Material>(root + "/Materials/" + skyName + "_skybox.mat");
                if (sky != null) RenderSettings.skybox = sky;
            }

            EditorSceneManager.SaveScene(scene, root + "/GameKit_Playable.unity");
            Debug.Log("GameKit: playable demo saved to " + root + "/GameKit_Playable.unity - press Play. WASD to walk, Shift to run, T to change the time.");
        }
    }
}
#endif
