using System;

public static class DuelSceneTransitionChecks
{
#if UNITY_EDITOR
    [UnityEditor.MenuItem("Tank Duel/Tests/Check Scene Transitions")]
    private static void RunFromMenu()
    {
        Run();
        UnityEngine.Debug.Log("Scene transition checks passed.");
    }
#endif

    public static void Run()
    {
        const string arena = "Duel_Arctic";
        var draw = DuelArenaDraw.Plan(6, 0, "5,2,4", new Random(42).Next);
        Require(!DuelSceneTransition.IsLoading, "A transition is already active");
        try
        {
            Require(!DuelSceneTransition.TryBegin(arena, true, () => false, draw), "Rejected load");
            Require(!DuelSceneTransition.IsLoading, "Rejected load releases the transition");

            var failure = new InvalidOperationException("Simulated load failure");
            try
            {
                DuelSceneTransition.TryBegin(arena, true, () => throw failure);
                throw new Exception("Load failure should propagate to the caller");
            }
            catch (InvalidOperationException error) when (ReferenceEquals(error, failure))
            {
                Require(!DuelSceneTransition.IsLoading, "Thrown load releases the transition");
            }

            Require(DuelSceneTransition.TryBegin(arena, true, () => true, draw), "Retry can start");
            Require(!DuelSceneTransition.TryBegin(arena, true,
                () => throw new Exception("Duplicate should never request a load")), "Duplicate load");
            Require(!DuelSceneTransition.ConsumeMatchStart("Duel_Jungle", out var unrelated) &&
                !unrelated.HasValue, "Unrelated scene");
            Require(DuelSceneTransition.ConsumeMatchStart(arena, out var received) &&
                received?.Index == 5 && received?.Remaining == "2,4", "Carry draw across scenes");
            Require(!DuelSceneTransition.ConsumeMatchStart(arena, out var duplicate) &&
                !duplicate.HasValue, "Launch consumed only once");
            DuelSceneTransition.Complete(arena);

            Require(DuelSceneTransition.TryBegin(arena, false, () => true), "Return to menu");
            Require(!DuelSceneTransition.ConsumeMatchStart(arena), "Menu load stays in menu");
        }
        finally
        {
            DuelSceneTransition.Complete(arena);
        }
    }

    private static void Require(bool passed, string name)
    {
        if (!passed) throw new InvalidOperationException("Scene transition check failed - " + name);
    }
}
