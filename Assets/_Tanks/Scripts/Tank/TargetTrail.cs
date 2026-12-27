using UnityEngine;

namespace Tanks.Complete
{
    // Retain one sample before the look-back window for interpolation at its edge.
    internal sealed class TargetTrail
    {
        private Vector4[] samples = new Vector4[64];
        private int first, count;

        public void Clear() => first = count = 0;

        private int Index(int offset) => (first + offset) & (samples.Length - 1);

        public void Add(Vector3 position, float now, float window)
        {
            while (count >= 2 && now - samples[Index(1)].w > window)
            {
                first = Index(1);
                count--;
            }

            if (count == samples.Length)
            {
                // The capacity stays a power of two so wrapping never needs division.
                var larger = new Vector4[2 * count];
                System.Array.Copy(samples, first, larger, 0, count - first);
                System.Array.Copy(samples, 0, larger, count - first, first);
                samples = larger;
                first = 0;
            }
            samples[Index(count)] = new Vector4(position.x, position.y, position.z, now);
            count++;
        }

        public Vector3 At(float time)
        {
            if (count == 0) return Vector3.zero;
            int low = 0, high = count;
            // The last sample at or before the requested time wins even when timestamps tie.
            while (low < high)
            {
                int middle = (low + high) / 2;
                if (samples[Index(middle)].w <= time) low = middle + 1;
                else high = middle;
            }
            if (low == 0) return samples[first];
            Vector4 a = samples[Index(low - 1)];
            if (low == count) return a;
            Vector4 b = samples[Index(low)];
            return Vector3.Lerp(a, b, Mathf.InverseLerp(a.w, b.w, time));
        }
    }
}
