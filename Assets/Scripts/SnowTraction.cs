using UnityEngine;

namespace Tanks.Complete
{
    public static class SnowTraction
    {
        // World-space velocity keeps some of the old heading as the hull turns.
        // At full speed, coasting takes 0.38 s. Counter-steering brakes sooner.
        public static Vector3 Step(Vector3 current, Vector3 target, float speed, float dt)
        {
            float seconds = target.sqrMagnitude < 0.0001f ? 0.38f :
                Vector3.Dot(current, target) < 0f ? 0.16f : 0.24f;
            return Vector3.MoveTowards(current, target, speed * dt / seconds);
        }

        public static Vector3 Clip(Vector3 velocity, Vector3 normal)
        {
            // Ignore the floor. Keep the component along a wall when sliding past it.
            if (Mathf.Abs(normal.y) > 0.7f) return velocity;
            normal.y = 0f;
            normal.Normalize();
            return velocity - normal * Mathf.Min(0f, Vector3.Dot(velocity, normal));
        }
    }
}
