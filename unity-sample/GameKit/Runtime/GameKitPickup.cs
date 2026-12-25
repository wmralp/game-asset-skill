// Small runtime helper added to pickup prefabs (coins, gems, stars, hearts, orbs...):
// spins and bobs the object. Safe to delete or replace with your own logic.
using UnityEngine;

namespace GameKit
{
    public class GameKitPickup : MonoBehaviour
    {
        public float spinDegreesPerSecond = 90f;
        public float bobHeight = 0.1f;
        public float bobSpeed = 2f;
        public Vector3 spinAxis = Vector3.up;
        public bool useUnscaledTime = false;

        Vector3 start;

        void Start() { start = transform.localPosition; }

        void Update()
        {
            float dt = useUnscaledTime ? Time.unscaledDeltaTime : Time.deltaTime;
            float t = useUnscaledTime ? Time.unscaledTime : Time.time;
            transform.Rotate(spinAxis, spinDegreesPerSecond * dt, Space.World);
            transform.localPosition = start + Vector3.up * (Mathf.Sin(t * bobSpeed) * bobHeight);
        }
    }
}
