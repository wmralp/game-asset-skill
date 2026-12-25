// Flickers emission on every renderer of this object and pulses any child Light.
// Added automatically to light-emitting prefabs (campfires, torches, lanterns, neon...).
// Works with Built-in, URP and HDRP materials because it only touches _EmissionColor /
// _EmissiveColor when the material has that property.
using UnityEngine;

namespace GameKit
{
    public class GameKitPulse : MonoBehaviour
    {
        [Tooltip("Flicker speed (noise units per second). Fire: 5-9, neon: 1.5-3, magical: 0.8-2.")]
        public float speed = 5f;
        [Tooltip("Emission flicker depth, 0 = steady, 1 = fully off at the darkest point.")]
        [Range(0f, 1f)] public float emissionAmount = 0.35f;
        [Tooltip("Light intensity flicker depth.")]
        [Range(0f, 1f)] public float lightAmount = 0.45f;
        [Tooltip("High-frequency crackle on top of the slow flicker (0 = smooth sine-like breathing).")]
        [Range(0f, 1f)] public float crackle = 0.25f;
        public bool useUnscaledTime = false;

        Material[] mats;
        Color[] baseEmission;
        bool[] hasEmission;
        Light[] lights;
        float[] baseLight;
        float seed;

        void Start() { Capture(); }

        public void Capture()
        {
            seed = Random.value * 100f;
            var renderers = GetComponentsInChildren<Renderer>(true);
            var ml = new System.Collections.Generic.List<Material>();
            foreach (var r in renderers)
            {
                if (r == null) continue;
                foreach (var m in r.materials)
                {
                    if (m == null) continue;
                    if (m.HasProperty("_EmissionColor") || m.HasProperty("_EmissiveColor")) ml.Add(m);
                }
            }
            mats = ml.ToArray();
            baseEmission = new Color[mats.Length];
            hasEmission = new bool[mats.Length];
            for (int i = 0; i < mats.Length; i++)
            {
                var m = mats[i];
                if (m.HasProperty("_EmissionColor"))
                {
                    baseEmission[i] = m.GetColor("_EmissionColor");
                    hasEmission[i] = baseEmission[i].maxColorComponent > 0.001f || m.IsKeywordEnabled("_EMISSION");
                }
                else if (m.HasProperty("_EmissiveColor"))
                {
                    baseEmission[i] = m.GetColor("_EmissiveColor");
                    hasEmission[i] = baseEmission[i].maxColorComponent > 0.001f;
                }
            }
            lights = GetComponentsInChildren<Light>(true);
            baseLight = new float[lights.Length];
            for (int i = 0; i < lights.Length; i++) baseLight[i] = lights[i].intensity;
        }

        void Update()
        {
            if (mats == null) Capture();
            float t = useUnscaledTime ? Time.unscaledTime : Time.time;
            float slow = Mathf.PerlinNoise(seed, t * speed);
            float fast = Mathf.PerlinNoise(seed + 37.3f, t * speed * 3.7f);
            float f = slow * (1f - crackle) + fast * crackle;
            float e = 1f - emissionAmount + emissionAmount * f * 2f;
            float l = 1f - lightAmount + lightAmount * f * 2f;
            for (int i = 0; i < mats.Length; i++)
            {
                if (mats[i] == null) continue;
                Color c = baseEmission[i];
                if (!hasEmission[i] && c.maxColorComponent <= 0.001f) continue;
                if (mats[i].HasProperty("_EmissionColor")) mats[i].SetColor("_EmissionColor", c * e);
                else if (mats[i].HasProperty("_EmissiveColor")) mats[i].SetColor("_EmissiveColor", c * e);
            }
            for (int i = 0; i < lights.Length; i++)
            {
                if (lights[i] == null) continue;
                lights[i].intensity = baseLight[i] * l;
            }
        }
    }
}
