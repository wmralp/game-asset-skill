// GameKit - plays a character's idle / walk / run frames by swapping meshes.
// Works in every render pipeline with no extra package. The importer fills the clips
// from Models/Anim/<name>/ and builds the <name>_Animated prefab.
using System;
using UnityEngine;

namespace GameKit
{
    [RequireComponent(typeof(MeshFilter))]
    public class GameKitMeshFlipbook : MonoBehaviour
    {
        [Serializable]
        public class Clip
        {
            public string name = "idle";
            [Tooltip("Frames per second at normal speed.")] public float fps = 12f;
            [Tooltip("Ground speed (m/s) the clip was made for; 0 = plays in place (idle).")] public float speed = 0f;
            public Mesh[] frames = new Mesh[0];
        }

        public Clip[] clips = new Clip[0];
        public string current = "idle";
        [Tooltip("Multiplies the frame rate (the player controller sets it from the walking speed).")]
        public float playbackSpeed = 1f;
        public bool useUnscaledTime = false;

        MeshFilter mf;
        Clip clip;
        float t;

        void Awake() { mf = GetComponent<MeshFilter>(); Play(current, true); }

        public Clip Find(string clipName)
        {
            foreach (var c in clips) if (c != null && c.name == clipName) return c;
            return null;
        }

        /// <summary>Switch to a clip by name ("idle", "walk", "run"). Keeps the phase so steps stay smooth.</summary>
        public void Play(string clipName, bool restart = false)
        {
            var c = Find(clipName);
            if (c == null || c.frames == null || c.frames.Length == 0) return;
            if (c == clip && !restart) return;
            float phase = (clip != null && clip.frames.Length > 0 && !restart) ? t / clip.frames.Length : 0f;
            clip = c;
            current = clipName;
            t = phase * clip.frames.Length;
            Apply();
        }

        void Update()
        {
            if (clip == null || clip.frames.Length == 0) return;
            float dt = useUnscaledTime ? Time.unscaledDeltaTime : Time.deltaTime;
            t = Mathf.Repeat(t + dt * clip.fps * Mathf.Max(0f, playbackSpeed), clip.frames.Length);
            Apply();
        }

        void Apply()
        {
            if (mf == null) mf = GetComponent<MeshFilter>();
            int i = Mathf.Clamp(Mathf.FloorToInt(t), 0, clip.frames.Length - 1);
            if (clip.frames[i] != null && mf.sharedMesh != clip.frames[i]) mf.sharedMesh = clip.frames[i];
        }
    }
}
