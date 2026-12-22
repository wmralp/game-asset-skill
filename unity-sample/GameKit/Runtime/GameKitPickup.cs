// Small runtime helper added to pickup prefabs (coins, gems, stars, hearts):
// spins and bobs the object. Safe to delete or replace with your own logic.
using UnityEngine;

namespace GameKit
{
    public class GameKitPickup : MonoBehaviour
    {
        public float spinDegreesPerSecond = 90f;
        public float bobHeight = 0.1f;
        public float bobSpeed = 2f;
        Vector3 start;

        void Start() { start = transform.localPosition; }

        void Update()
        {
            transform.Rotate(0f, spinDegreesPerSecond * Time.deltaTime, 0f, Space.World);
            transform.localPosition = start + Vector3.up * (Mathf.Sin(Time.time * bobSpeed) * bobHeight);
        }
    }
}
