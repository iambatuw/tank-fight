using System;
using Tanks.Complete;
using UnityEngine;

public static class SnowTractionChecks
{
#if UNITY_EDITOR
    [UnityEditor.MenuItem("Tank Duel/Tests/Check Snow Traction")]
    private static void RunFromMenu()
    {
        Run();
        Debug.Log("Snow traction checks passed.");
    }
#endif

    public static void Run()
    {
        foreach (float speed in new[] { 9f, 11f, 12f, 13f, 16f })
        {
            CheckDrive(speed, 0.01f);
            CheckDrive(speed, 0.02f);
            foreach (float scale in new[] { 0.85f, 1f, 1.05f })
            foreach (float direction in new[] { -1f, 1f })
            foreach (float dt in new[] { 0.01f, 0.02f })
                CheckApproach(speed, scale, direction, dt);
        }
        var diagonal = new Vector3(3f, 0f, 4f);
        Require(SnowTraction.Clip(diagonal, Vector3.left) == Vector3.forward * 4f, "Wall slide");
        Require(SnowTraction.Clip(diagonal, Vector3.right) == diagonal, "Leaving wall");
        Require(SnowTraction.Clip(diagonal, Vector3.up) == diagonal, "Ground contact");
    }

    private static void CheckApproach(float speed, float scale, float direction, float dt)
    {
        float remaining = 10f;
        Vector3 velocity = Vector3.forward * (speed * scale * direction);
        for (int i = 0; i < 3f / dt; i++)
        {
            float throttle = remaining < 1.2f ? 0f :
                SnowTraction.ApproachThrottle(direction, remaining, speed, scale);
            Require(throttle * direction >= 0f && Mathf.Abs(throttle) <= 1f, "Throttle bounds");
            velocity = SnowTraction.Step(velocity, Vector3.forward * (speed * scale * throttle), speed, dt);
            remaining -= direction * velocity.z * dt;
        }
        Require(velocity == Vector3.zero && remaining >= 0f && remaining < 1.2f,
            $"Bot arrival at speed {speed}, scale {scale}, direction {direction}, dt {dt}");
    }

    private static void CheckDrive(float speed, float dt)
    {
        var full = Vector3.forward * speed;
        var velocity = Vector3.zero;
        for (int i = 0; i < 30; i++)
            velocity = SnowTraction.Step(velocity, full, speed, dt);
        Require(velocity == full, "Cruise speed");

        var turn = SnowTraction.Step(full, Vector3.right * speed, speed, dt);
        Require(turn.x > 0 && turn.z > 0 && turn.magnitude <= speed, "Turn inertia");
        var coast = SnowTraction.Step(full, Vector3.zero, speed, dt);
        var brake = SnowTraction.Step(full, -full, speed, dt);
        Require(brake.z < coast.z && brake.z > 0, "Counter-throttle");

        float distance = 0f;
        for (int i = 0; i < 50; i++)
        {
            velocity = SnowTraction.Step(velocity, Vector3.zero, speed, dt);
            distance += velocity.z * dt;
        }
        Require(velocity == Vector3.zero, "Complete stop");
        Require(Mathf.Abs(distance / speed - 0.19f) <= dt, "Stopping distance");
    }

    private static void Require(bool passed, string check)
    {
        if (!passed) throw new InvalidOperationException("Snow traction failed - " + check);
    }
}
