using System;

public static class DuelSceneTransitionChecks
{
    [UnityEditor.MenuItem("Tank Duel/Tests/Check Scene Transitions")]
    public static void Run()
    {
        const string arena = "Duel_Arctic";
        try
        {
            Require(!DuelSceneTransition.TryBegin(arena, true, () => false), "Rejected load");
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

            Require(DuelSceneTransition.TryBegin(arena, true, () => true), "Retry can start");
            Require(!DuelSceneTransition.TryBegin(arena, true,
                () => throw new Exception("Duplicate should never request a load")), "Duplicate load");
            Require(!DuelSceneTransition.ConsumeMatchStart("Duel_Jungle"), "Unrelated scene");
            Require(DuelSceneTransition.ConsumeMatchStart(arena), "Match launch");
            Require(!DuelSceneTransition.ConsumeMatchStart(arena), "Launch consumed only once");
            DuelSceneTransition.Complete(arena);

            Require(DuelSceneTransition.TryBegin(arena, false, () => true), "Return to menu");
            Require(!DuelSceneTransition.ConsumeMatchStart(arena), "Menu load stays in menu");
            UnityEngine.Debug.Log("Scene transition checks passed.");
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
