using System;
using Tanks.Complete;
using UnityEngine;

internal static class TargetTrailChecks
{
    public static void Run()
    {
        var trail = new TargetTrail();
        Require(trail.At(0f), Vector3.zero);
        trail.Add(Vector3.left, 1f, 1f);
        trail.Add(Vector3.right, 1f, 1f);
        Require(trail.At(1f), Vector3.right);
        Require(trail.At(0f), Vector3.left);
        Require(trail.At(2f), Vector3.right);

        trail.Clear();
        float now = 0f;
        for (int i = 0; i < 10000; i++)
        {
            // Grow a wrapped buffer as the update rate changes in the middle of a chase.
            now += i < 500 ? 1f / 30f : i < 2000 ? 1f / 240f : 1f / 60f;
            var position = new Vector3(now, 2f, -2f * now);
            trail.Add(position, now, 1.08f);
            if (now < 1f) continue;
            Require(trail.At(now - .28f), position - new Vector3(.28f, 0f, -.56f));
            Require(trail.At(now - .73f), position - new Vector3(.73f, 0f, -1.46f));
        }

        trail.Clear();
        trail.Add(Vector3.up, 200f, 1f);
        Require(trail.At(0f), Vector3.up);
        trail.Add(Vector3.up * 3f, 204f, 1f);
        Require(trail.At(202f), Vector3.up * 2f);
    }

    private static void Require(Vector3 actual, Vector3 expected)
    {
        if ((actual - expected).sqrMagnitude > 1e-8f)
            throw new InvalidOperationException($"Unexpected target position {actual}, expected {expected}");
    }
}
