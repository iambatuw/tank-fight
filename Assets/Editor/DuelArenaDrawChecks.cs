using System;
using System.Collections.Generic;

public static class DuelArenaDrawChecks
{
#if UNITY_EDITOR
    [UnityEditor.MenuItem("Tank Duel/Tests/Check Arena Rotation")]
    private static void RunFromMenu()
    {
        Run();
        UnityEngine.Debug.Log("Arena rotation checks passed.");
    }
#endif

    public static void Run()
    {
        // Local state only. Never overwrite a developer's or player's saved rotation.
        var random = new Random(42);
        const int count = 6;
        int last = -1;
        string saved = "";
        var seen = new HashSet<int>();
        for (int cycle = 0; cycle < 100; cycle++)
        {
            seen.Clear();
            for (int i = 0; i < count; i++)
            {
                var next = DuelArenaDraw.Plan(count, last, saved, random.Next).Value;
                Require(next.Index >= 0 && next.Index < count, "Valid index");
                Require(next.Index != last, "No consecutive repeats");
                Require(seen.Add(next.Index), "One appearance per cycle");
                last = next.Index;
                saved = next.Remaining;
            }
            Require(saved.Length == 0, "Cycle exhausted");
        }

        var retry = DuelArenaDraw.Plan(count, 0, "4,1,3,2", random.Next).Value;
        Require(retry.Index == 4 && retry.Remaining == "1,3,2", "Preserve saved order");
        var recovered = DuelArenaDraw.Plan(count, 4, "x,4,-1,2,2,8,3,5", random.Next, i => i != 2).Value;
        Require(recovered.Index == 3 && recovered.Remaining == "5", "Invalid and unavailable entries");
        var single = DuelArenaDraw.Plan(count, 3, "1,4", random.Next, i => i == 3).Value;
        Require(single.Index == 3 && single.Remaining == "", "One available arena");
        Require(!DuelArenaDraw.Plan(count, 2, "1,4", random.Next, _ => false).HasValue, "No available arena");
    }

    private static void Require(bool passed, string name)
    {
        if (!passed) throw new InvalidOperationException("Arena rotation check failed - " + name);
    }
}
