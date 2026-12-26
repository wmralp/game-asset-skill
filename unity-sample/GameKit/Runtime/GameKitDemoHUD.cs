// GameKit - on-screen help and time-of-day keys for the playable demo.
// T / Shift+T: one hour later / earlier, C: clouds on/off, P: pause the day cycle.
using UnityEngine;
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
using UnityEngine.InputSystem;
#endif

namespace GameKit
{
    public class GameKitDemoHUD : MonoBehaviour
    {
        public GameKitSun sun;
        public bool show = true;
        float savedDayLength = 4f;

        static bool Down(KeyCode legacy)
        {
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
            var k = Keyboard.current;
            if (k == null) return false;
            switch (legacy)
            {
                case KeyCode.T: return k.tKey.wasPressedThisFrame;
                case KeyCode.C: return k.cKey.wasPressedThisFrame;
                case KeyCode.P: return k.pKey.wasPressedThisFrame;
                case KeyCode.H: return k.hKey.wasPressedThisFrame;
            }
            return false;
#else
            return Input.GetKeyDown(legacy);
#endif
        }

        static bool Shift()
        {
#if ENABLE_INPUT_SYSTEM && !ENABLE_LEGACY_INPUT_MANAGER
            return Keyboard.current != null && Keyboard.current.leftShiftKey.isPressed;
#else
            return Input.GetKey(KeyCode.LeftShift);
#endif
        }

        void Update()
        {
            if (sun == null) sun = FindObjectOfType<GameKitSun>();
            if (Down(KeyCode.H)) show = !show;
            if (sun == null) return;
            if (Down(KeyCode.T)) sun.timeOfDay = Mathf.Repeat(sun.timeOfDay + (Shift() ? -1f : 1f), 24f);
            if (Down(KeyCode.C)) sun.clouds = sun.clouds > 0.5f ? 0f : 0.85f;
            if (Down(KeyCode.P))
            {
                if (sun.dayLengthMinutes > 0f) { savedDayLength = sun.dayLengthMinutes; sun.dayLengthMinutes = 0f; }
                else sun.dayLengthMinutes = savedDayLength;
            }
        }

        void OnGUI()
        {
            if (!show) return;
            string clock = sun != null ? string.Format("{0:00}:{1:00}", Mathf.FloorToInt(sun.timeOfDay), Mathf.FloorToInt((sun.timeOfDay % 1f) * 60f)) : "--:--";
            string text = "GameKit playable demo   " + clock +
                          "\nWASD / arrows: walk   Shift: run   Space: jump" +
                          "\nRight mouse: look   Wheel: zoom" +
                          "\nT / Shift+T: +1 h / -1 h   C: clouds   P: pause the day   H: hide";
            var r = new Rect(12, 12, 430, 74);
            GUI.color = new Color(0f, 0f, 0f, 0.55f);
            GUI.Box(r, GUIContent.none);
            GUI.color = Color.white;
            GUI.Label(new Rect(r.x + 8, r.y + 4, r.width - 16, r.height - 8), text);
        }
    }
}
