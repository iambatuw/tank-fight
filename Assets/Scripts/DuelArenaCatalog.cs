public static class DuelArenaCatalog
{
    public const string Arctic = "Duel_Arctic";

    public static readonly string[] Scenes =
    {
        "Duel_Jungle", "Duel_Desert", "Duel_Moon",
        "Duel_Canyon", "Duel_Harbor", Arctic
    };

    public static string ScenePath(string scene) => "Assets/Scenes/" + scene + ".unity";
}
