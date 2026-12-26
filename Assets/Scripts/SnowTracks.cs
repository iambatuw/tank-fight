using UnityEngine;
using UnityEngine.Rendering;

namespace Tanks.Complete
{
    // Two short, world-space trails make the difference between heading and travel visible.
    public sealed class SnowTracks : MonoBehaviour
    {
        private TrailRenderer left, right;
        private Material snow;
        private Vector3 previous;

        private void Awake()
        {
            var shader = Shader.Find("Sprites/Default");
            if (shader == null || !shader.isSupported)
            {
                enabled = false;
                return;
            }

            snow = new Material(shader) { name = "Compressed snow" };
            left = CreateTrail("Left track");
            right = CreateTrail("Right track");
        }

        private TrailRenderer CreateTrail(string label)
        {
            var trail = new GameObject(label).AddComponent<TrailRenderer>();
            trail.transform.SetParent(transform, false);
            trail.emitting = false;
            trail.sharedMaterial = snow;
            trail.time = 1.2f;
            trail.widthMultiplier = 0.28f;
            trail.startColor = new Color(0.18f, 0.39f, 0.52f, 0.34f);
            trail.endColor = new Color(0.36f, 0.60f, 0.72f, 0f);
            trail.shadowCastingMode = ShadowCastingMode.Off;
            trail.receiveShadows = false;
            return trail;
        }

        private void OnEnable()
        {
            previous = transform.position;
        }

        private void OnDisable()
        {
            if (left != null) left.Clear();
            if (right != null) right.Clear();
        }

        private void LateUpdate()
        {
            Vector3 center = transform.position;
            center.y = 0.06f; // Just above the station road and ground details.
            previous.y = center.y;
            float distanceSquared = (center - previous).sqrMagnitude;
            if (distanceSquared < 0.04f) return;
            previous = center;
            if (distanceSquared > 9f)
            {
                left.Clear();
                right.Clear();
            }

            Vector3 offset = transform.right * 0.72f;
            offset.y = 0f;
            left.AddPosition(center - offset);
            right.AddPosition(center + offset);
        }

        private void OnDestroy()
        {
            if (snow != null) Destroy(snow);
        }
    }
}
