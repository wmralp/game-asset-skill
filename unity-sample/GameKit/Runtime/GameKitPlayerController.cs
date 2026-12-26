// GameKit - simple third-person controller for the playable demo (and a good start for your game).
// WASD / arrow keys move relative to the camera, Shift runs, Space jumps.
// Works with the old Input Manager and with the new Input System package.
using UnityEngine;
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
using UnityEngine.InputSystem;
#endif

namespace GameKit
{
    [RequireComponent(typeof(CharacterController))]
    public class GameKitPlayerController : MonoBehaviour
    {
        public float walkSpeed = 1.6f;
        public float runSpeed = 4.2f;
        public float acceleration = 10f;
        [Tooltip("Degrees per second the character turns toward the move direction.")]
        public float turnSpeed = 540f;
        public float jumpHeight = 0.9f;
        public float gravity = -20f;
        [Tooltip("Camera that defines 'forward'. Empty = Camera.main.")]
        public Transform cameraTransform;
        [Tooltip("Plays idle / walk / run. Empty = found in children.")]
        public GameKitMeshFlipbook flipbook;

        CharacterController cc;
        Vector3 velocity;
        float speed;

        void Awake()
        {
            cc = GetComponent<CharacterController>();
            if (flipbook == null) flipbook = GetComponentInChildren<GameKitMeshFlipbook>();
        }

        static Vector2 ReadMove()
        {
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
            var k = Keyboard.current;
            if (k == null) return Vector2.zero;
            float x = (k.dKey.isPressed || k.rightArrowKey.isPressed ? 1f : 0f) - (k.aKey.isPressed || k.leftArrowKey.isPressed ? 1f : 0f);
            float y = (k.wKey.isPressed || k.upArrowKey.isPressed ? 1f : 0f) - (k.sKey.isPressed || k.downArrowKey.isPressed ? 1f : 0f);
            return Vector2.ClampMagnitude(new Vector2(x, y), 1f);
#else
            return Vector2.ClampMagnitude(new Vector2(Input.GetAxisRaw("Horizontal"), Input.GetAxisRaw("Vertical")), 1f);
#endif
        }

        static bool RunHeld()
        {
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
            return Keyboard.current != null && Keyboard.current.leftShiftKey.isPressed;
#else
            return Input.GetKey(KeyCode.LeftShift) || Input.GetKey(KeyCode.RightShift);
#endif
        }

        static bool JumpPressed()
        {
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
            return Keyboard.current != null && Keyboard.current.spaceKey.wasPressedThisFrame;
#else
            return Input.GetKeyDown(KeyCode.Space);
#endif
        }

        void Update()
        {
            var cam = cameraTransform != null ? cameraTransform : (Camera.main != null ? Camera.main.transform : null);
            Vector2 mv = ReadMove();
            Vector3 fwd = cam != null ? Vector3.ProjectOnPlane(cam.forward, Vector3.up).normalized : Vector3.forward;
            if (fwd.sqrMagnitude < 0.01f) fwd = Vector3.forward;
            Vector3 right = Vector3.Cross(Vector3.up, fwd);
            Vector3 dir = fwd * mv.y + right * mv.x;
            bool moving = dir.sqrMagnitude > 0.01f;
            float target = moving ? (RunHeld() ? runSpeed : walkSpeed) * Mathf.Clamp01(dir.magnitude) : 0f;
            speed = Mathf.MoveTowards(speed, target, acceleration * Time.deltaTime);
            if (moving)
            {
                var want = Quaternion.LookRotation(dir.normalized, Vector3.up);
                transform.rotation = Quaternion.RotateTowards(transform.rotation, want, turnSpeed * Time.deltaTime);
            }
            if (cc.isGrounded)
            {
                if (velocity.y < 0f) velocity.y = -2f;
                if (JumpPressed()) velocity.y = Mathf.Sqrt(jumpHeight * -2f * gravity);
            }
            velocity.y += gravity * Time.deltaTime;
            Vector3 horizontal = transform.forward * speed;
            cc.Move((horizontal + Vector3.up * velocity.y) * Time.deltaTime);
            Animate();
        }

        void Animate()
        {
            if (flipbook == null) return;
            var walk = flipbook.Find("walk");
            var run = flipbook.Find("run");
            if (speed < 0.15f) { flipbook.Play("idle"); flipbook.playbackSpeed = 1f; return; }
            bool useRun = run != null && speed > (walkSpeed + runSpeed) * 0.5f;
            var c = useRun ? run : walk;
            if (c == null) return;
            flipbook.Play(c.name);
            // match the feet to the ground speed so they do not slide
            flipbook.playbackSpeed = c.speed > 0.01f ? Mathf.Clamp(speed / c.speed, 0.4f, 2.2f) : 1f;
        }
    }
}
