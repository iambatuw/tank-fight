// This alias is compiled only by the .NET checks project, outside Unity's Assets folder.
global using PlayerPrefs = InMemoryPreferences;
using System.Collections.Generic;

internal static class InMemoryPreferences
{
    private static readonly Dictionary<string, object> Values = new();
    public static int Saves { get; private set; }

    public static void Reset()
    {
        Values.Clear();
        Saves = 0;
    }

    public static int GetInt(string key, int fallback = 0) =>
        Values.TryGetValue(key, out var value) && value is int number ? number : fallback;

    public static string GetString(string key, string fallback = "") =>
        Values.TryGetValue(key, out var value) && value is string text ? text : fallback;

    public static void SetInt(string key, int value) => Values[key] = value;
    public static void SetString(string key, string value) => Values[key] = value;
    public static void Save() => Saves++;
}
