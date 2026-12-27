using System;
using UnityEngine;

// A scene may consume its launch request once. Requests never survive a game restart.
public static class DuelSceneTransition
{
    public static bool IsLoading { get; private set; }
    private static string destination;
    private static bool startMatch;
    private static DuelArenaDraw? pendingArena;

    [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.SubsystemRegistration)]
    private static void Reset()
    {
        IsLoading = false;
        destination = null;
        startMatch = false;
        pendingArena = null;
    }

    public static bool TryBegin(string scene, bool play, Func<bool> requestLoad, DuelArenaDraw? arena = null)
    {
        if (IsLoading || string.IsNullOrEmpty(scene)) return false;
        IsLoading = true;
        destination = scene;
        startMatch = play;
        pendingArena = play ? arena : null;
        bool accepted = false;
        try
        {
            accepted = requestLoad();
            return accepted;
        }
        finally
        {
            if (!accepted) Reset();
        }
    }

    public static bool ConsumeMatchStart(string scene) => ConsumeMatchStart(scene, out _);

    public static bool ConsumeMatchStart(string scene, out DuelArenaDraw? arena)
    {
        arena = null;
        if (!IsLoading || destination != scene || !startMatch) return false;
        startMatch = false;
        arena = pendingArena;
        pendingArena = null;
        return true;
    }

    public static void Complete(string scene)
    {
        if (destination == scene) Reset();
    }
}
