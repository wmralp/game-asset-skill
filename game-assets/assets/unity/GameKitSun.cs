// GameKit - a sun that follows the time of day. Put it on the scene's Directional Light.
// The light's angle, colour (colour temperature: warm at sunrise and sunset, white at noon),
// strength and shadow softness follow the clock, so shadows are long at morning and evening
// and short at noon, and the ambient sky light warms and cools with it.
using UnityEngine;
using UnityEngine.Rendering;

namespace GameKit
{
    [ExecuteAlways]
    [RequireComponent(typeof(Light))]
    public class GameKitSun : MonoBehaviour
    {
        [Range(0f, 24f)] [Tooltip("Hour of the day, 0-24. 6 = sunrise, 12 = noon, 18 = sunset.")]
        public float timeOfDay = 16.5f;
        [Tooltip("Real minutes for a full 24 h day in Play mode. 0 = the clock stands still.")]
        public float dayLengthMinutes = 0f;
        [Tooltip("Compass direction of north in the scene (degrees around Y). Turns the whole sun path.")]
        public float northDegrees = 0f;
        [Range(0f, 80f)] [Tooltip("Highest sun elevation at noon (degrees). ~62 = summer mid-latitudes, ~30 = winter.")]
        public float noonElevation = 62f;
        [Range(0f, 1f)] [Tooltip("0 = clear sky, crisp shadows. 1 = overcast, faint soft shadows.")]
        public float clouds = 0f;
        [Tooltip("Light intensity at noon on a clear day.")]
        public float maxIntensity = 1.35f;
        public bool driveAmbient = true;
        public bool driveFog = false;

        Light sun;

        void OnEnable() { sun = GetComponent<Light>(); Apply(); }
        void OnValidate() { if (sun == null) sun = GetComponent<Light>(); Apply(); }

        void Update()
        {
            if (Application.isPlaying && dayLengthMinutes > 0f)
                timeOfDay = Mathf.Repeat(timeOfDay + 24f * Time.deltaTime / (dayLengthMinutes * 60f), 24f);
            Apply();
        }

        /// <summary>Same sun path as the GameKit Python renderer (cinematic.sun_position).</summary>
        public static void SunPath(float hour, float noonEl, out float azimuth, out float elevation)
        {
            elevation = noonEl * Mathf.Sin(Mathf.PI * (hour - 6f) / 12f);
            azimuth = -105f + 210f * (hour - 6f) / 12f;
        }

        public void Apply()
        {
            if (sun == null) return;
            float az, el;
            SunPath(timeOfDay, noonElevation, out az, out el);
            float elR = Mathf.Max(el, -6f) * Mathf.Deg2Rad, azR = (az + northDegrees) * Mathf.Deg2Rad;
            var toSun = new Vector3(Mathf.Sin(azR) * Mathf.Cos(elR), Mathf.Sin(elR), Mathf.Cos(azR) * Mathf.Cos(elR));
            transform.rotation = Quaternion.LookRotation(-toSun, Vector3.up);

            float day = Mathf.Clamp01((el + 4f) / 24f);              // 0 twilight .. 1 full day
            float se = Mathf.Sin(Mathf.Max(el, 0.5f) * Mathf.Deg2Rad);
            float kelvin = 1850f + 4100f * (1f - Mathf.Exp(-Mathf.Max(el, 0f) / 13f));
            Color c = Mathf.CorrelatedColorTemperatureToRGB(kelvin);
            float m = Mathf.Max(c.r, Mathf.Max(c.g, c.b));
            if (m > 0f) c /= m;
            c.a = 1f;
            sun.color = c;
            float night = Mathf.Clamp01((el + 4f) / 5f);              // fades out just below the horizon
            sun.intensity = maxIntensity * (0.3f + 0.7f * Mathf.Sqrt(se)) * (1f - 0.7f * clouds) * night;
            sun.shadows = LightShadows.Soft;
            sun.shadowStrength = Mathf.Lerp(0.92f, 0.4f, clouds) * night;
            RenderSettings.sun = sun;

            if (driveAmbient || driveFog)
            {
                var skyDay = new Color(0.42f, 0.58f, 0.86f);
                var skyNight = new Color(0.05f, 0.07f, 0.16f);
                var grey = new Color(0.62f, 0.64f, 0.68f);
                float low = Mathf.Clamp01(1f - el / 22f);
                var sky = Color.Lerp(Color.Lerp(skyNight, skyDay, day), grey, clouds * 0.6f);
                var horizon = Color.Lerp(Color.Lerp(new Color(0.72f, 0.82f, 0.92f), c * 0.9f + new Color(0.1f, 0.05f, 0.05f), low), grey, clouds * 0.5f) * (0.25f + 0.75f * day);
                if (driveAmbient)
                {
                    RenderSettings.ambientMode = AmbientMode.Trilight;
                    RenderSettings.ambientSkyColor = sky * (0.75f + 0.35f * clouds);
                    RenderSettings.ambientEquatorColor = horizon * 0.8f;
                    RenderSettings.ambientGroundColor = new Color(0.24f, 0.22f, 0.2f) * (0.3f + 0.7f * day);
                }
                if (driveFog) RenderSettings.fogColor = horizon;
            }
        }
    }
}
