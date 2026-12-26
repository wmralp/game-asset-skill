// GameKit - third-person follow camera. Hold the right mouse button (or not, see orbitWithoutButton)
// and move the mouse to look around, scroll to zoom.
using UnityEngine;
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
using UnityEngine.InputSystem;
#endif

namespace GameKit
{
    public class GameKitFollowCamera : MonoBehaviour
    {
        public Transform target;
        public float distance = 4.5f;
        public float minDistance = 1.8f, maxDistance = 12f;
        [Tooltip("Height of the look-at point above the target's pivot (chest height).")]
        public float lookHeight = 1.35f;
        public float yaw = 0f;
        public float pitch = 18f;
        public float mouseSensitivity = 0.18f;
        public bool orbitWithoutButton = false;
        public float followSharpness = 12f;
        [Tooltip("Layers the camera should not pass through (walls, houses).")]
        public LayerMask obstacles = ~0;

        void Start()
        {
            if (target != null) yaw = target.eulerAngles.y;
        }

        void LateUpdate()
        {
            if (target == null) return;
            Vector2 md = Vector2.zero;
            float scroll = 0f;
            bool orbit = orbitWithoutButton;
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
            var m = Mouse.current;
            if (m != null)
            {
                orbit |= m.rightButton.isPressed;
                md = m.delta.ReadValue();
                scroll = m.scroll.ReadValue().y / 120f;
            }
#else
            orbit |= Input.GetMouseButton(1);
            md = new Vector2(Input.GetAxis("Mouse X"), Input.GetAxis("Mouse Y")) * 10f;
            scroll = Input.GetAxis("Mouse ScrollWheel") * 10f;
#endif
            if (orbit)
            {
                yaw += md.x * mouseSensitivity;
                pitch = Mathf.Clamp(pitch - md.y * mouseSensitivity, -10f, 70f);
            }
            distance = Mathf.Clamp(distance - scroll * 0.6f, minDistance, maxDistance);

            Vector3 focus = target.position + Vector3.up * lookHeight;
            Quaternion rot = Quaternion.Euler(pitch, yaw, 0f);
            float d = distance;
            RaycastHit hit;
            if (Physics.SphereCast(focus, 0.2f, rot * Vector3.back, out hit, distance, obstacles, QueryTriggerInteraction.Ignore)
                && !hit.transform.IsChildOf(target))
                d = Mathf.Max(minDistance * 0.5f, hit.distance - 0.1f);
            Vector3 want = focus + rot * Vector3.back * d;
            float k = 1f - Mathf.Exp(-followSharpness * Time.deltaTime);
            transform.position = Vector3.Lerp(transform.position, want, k);
            transform.rotation = Quaternion.LookRotation(focus - transform.position, Vector3.up);
        }
    }
}
