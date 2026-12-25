// GameKit - interactive grass. Put this on the player (and on NPCs, carts, balls...).
// Every frame the benders hand their positions, plus a short fading trail, to the
// GameKit/Grass shader, which pushes the blades away and lets them spring back.
using System.Collections.Generic;
using UnityEngine;

namespace GameKit
{
    [DisallowMultipleComponent]
    public class GameKitGrassBender : MonoBehaviour
    {
        public const int MaxPoints = 32;           // must match the shader arrays

        [Tooltip("How far around this object the grass bends (metres).")]
        public float radius = 0.6f;
        [Range(0f, 2f)] [Tooltip("How strongly the blades are pushed down and away.")]
        public float strength = 1f;
        [Tooltip("Seconds the trodden trail takes to spring back up. 0 = no trail.")]
        public float recoverTime = 1.6f;
        [Tooltip("Distance walked before a new trail point is dropped (metres).")]
        public float trailSpacing = 0.35f;
        [Tooltip("Height offset of the contact point (0 = the transform's position, usually the feet).")]
        public float footOffset = 0f;
        [Header("Demo")]
        [Tooltip("When > 0 the object walks in a circle of this radius in Play mode (used by the demo scene).")]
        public float demoCircleRadius = 0f;
        public float demoSpeed = 1.2f;

        struct TrailPoint { public Vector3 pos; public float time; }
        readonly List<TrailPoint> trail = new List<TrailPoint>();
        Vector3 demoCenter;

        static readonly List<GameKitGrassBender> active = new List<GameKitGrassBender>();
        static readonly Vector4[] points = new Vector4[MaxPoints];
        static readonly float[] strengths = new float[MaxPoints];
        static int lastFrame = -1;
        static readonly int idPoints = Shader.PropertyToID("_GKBenders");
        static readonly int idStr = Shader.PropertyToID("_GKBendStr");
        static readonly int idCount = Shader.PropertyToID("_GKBenderCount");

        void OnEnable() { if (!active.Contains(this)) active.Add(this); demoCenter = transform.position; }
        void OnDisable() { active.Remove(this); if (active.Count == 0) Shader.SetGlobalFloat(idCount, 0f); }

        Vector3 Contact() { return transform.position + Vector3.up * footOffset; }

        void Update()
        {
            if (demoCircleRadius > 0f && Application.isPlaying)
            {
                float a = Time.time * demoSpeed / Mathf.Max(0.1f, demoCircleRadius);
                var p = demoCenter + new Vector3(Mathf.Cos(a), 0f, Mathf.Sin(a)) * demoCircleRadius;
                var fwd = new Vector3(-Mathf.Sin(a), 0f, Mathf.Cos(a));
                transform.position = new Vector3(p.x, transform.position.y, p.z);
                transform.rotation = Quaternion.LookRotation(fwd, Vector3.up);
            }
            if (recoverTime > 0f)
            {
                var c = Contact();
                if (trail.Count == 0 || (trail[trail.Count - 1].pos - c).sqrMagnitude > trailSpacing * trailSpacing)
                    trail.Add(new TrailPoint { pos = c, time = Time.time });
                while (trail.Count > 0 && Time.time - trail[0].time > recoverTime) trail.RemoveAt(0);
                while (trail.Count > MaxPoints / 2) trail.RemoveAt(0);
            }
            else trail.Clear();
        }

        void LateUpdate()
        {
            if (lastFrame == Time.frameCount) return;  // one bender uploads for all of them
            lastFrame = Time.frameCount;
            Upload();
        }

        static void Upload()
        {
            int n = 0;
            // live positions first, so they are never dropped
            foreach (var b in active)
            {
                if (n >= MaxPoints) break;
                var c = b.Contact();
                points[n] = new Vector4(c.x, c.y, c.z, b.radius);
                strengths[n] = b.strength;
                n++;
            }
            foreach (var b in active)
            {
                for (int i = b.trail.Count - 1; i >= 0 && n < MaxPoints; i--)
                {
                    var t = b.trail[i];
                    float age = (Time.time - t.time) / Mathf.Max(0.01f, b.recoverTime);
                    float s = b.strength * (1f - Mathf.SmoothStep(0f, 1f, age));
                    if (s <= 0.01f) continue;
                    points[n] = new Vector4(t.pos.x, t.pos.y, t.pos.z, b.radius * 0.9f);
                    strengths[n] = s;
                    n++;
                }
            }
            for (int i = n; i < MaxPoints; i++) { points[i] = Vector4.zero; strengths[i] = 0f; }
            Shader.SetGlobalVectorArray(idPoints, points);
            Shader.SetGlobalFloatArray(idStr, strengths);
            Shader.SetGlobalFloat(idCount, n);
        }

        void OnDrawGizmosSelected()
        {
            Gizmos.color = new Color(0.4f, 0.9f, 0.4f, 0.6f);
            Gizmos.DrawWireSphere(Contact(), radius);
        }
    }
}
