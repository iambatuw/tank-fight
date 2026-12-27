using System;

internal static class ProgressChecks
{
    public static void CheckGarage()
    {
        const string coins = "TankDuel.Coins";
        const string marker = "TankDuel.CoinsInitialized";
        PlayerPrefs.Reset();
        Require(TankDuelData.Coins == 0 && PlayerPrefs.Saves == 0, "Reading a new profile");
        TankDuelData.AddCoins(50);
        Require(TankDuelData.Coins == 50 && PlayerPrefs.Saves == 1, "First award");
        PlayerPrefs.SetInt(coins, -100);
        TankDuelData.AddCoins(50);
        Require(TankDuelData.Coins == 50, "Negative balance recovery");
        TankDuelData.Coins = int.MaxValue - 1;
        TankDuelData.AddCoins(50);
        Require(TankDuelData.Coins == int.MaxValue, "Award overflow");

        for (int i = 1; i < TankDuel.Archetypes.Length; i++)
        {
            PlayerPrefs.Reset();
            int price = TankDuel.Archetypes[i].price;
            PlayerPrefs.SetInt(coins, price - 1);
            Require(!TankDuelData.TryBuyTank(i) && PlayerPrefs.Saves == 0, "Insufficient funds");
            PlayerPrefs.SetInt(coins, price + 7);
            Require(TankDuelData.Coins == price + 7 && PlayerPrefs.Saves == 0, "Missing legacy marker");
            Require(TankDuelData.TryBuyTank(i) && TankDuelData.IsTankUnlocked(i), "Tank unlock");
            Require(PlayerPrefs.GetInt(marker) == 1 && TankDuelData.Coins == 7 && PlayerPrefs.Saves == 1,
                "Balance and unlock saved together");
            Require(TankDuelData.TryBuyTank(i) && TankDuelData.Coins == 7 && PlayerPrefs.Saves == 1,
                "Duplicate purchase");
        }

        PlayerPrefs.Reset();
        int lastTank = TankDuel.Archetypes.Length - 1;
        PlayerPrefs.SetInt("TankDuel.UnlockedTank_" + lastTank, 1);
        PlayerPrefs.SetInt("TankDuel.P1Tank", int.MaxValue);
        PlayerPrefs.SetInt("TankDuel.P2Tank", -1);
        Require(TankDuelData.Player1TankIndex == 0 && TankDuelData.Player2TankIndex == 0, "Invalid selection");
        TankDuelData.Player2TankIndex = lastTank;
        Require(TankDuelData.Player1TankIndex == 0 && TankDuelData.Player2TankIndex == lastTank,
            "Independent player choices");
    }

    public static void CheckMatchHistory()
    {
        PlayerPrefs.Reset();
        PlayerPrefs.SetString("TankDuel.ArenaBag", "4,1,3,2");
        PlayerPrefs.SetInt("TankDuel.LastRandomArena", 0);
        PlayerPrefs.SetInt("TankDuel.LastBotTank", 1);
        var draw = TankDuelData.PlanArena(DuelArenaCatalog.Scenes.Length);
        Require(draw?.Index == 4 && PlayerPrefs.Saves == 0 && PlayerPrefs.GetString("TankDuel.ArenaBag") == "4,1,3,2",
            "An unconfirmed draw cannot consume an arena");
        TankDuelData.RecordMatchStart(draw, 3);
        Require(PlayerPrefs.Saves == 1 && TankDuelData.SelectedArena == 4 &&
            PlayerPrefs.GetInt("TankDuel.LastRandomArena") == 4 && PlayerPrefs.GetString("TankDuel.ArenaBag") == "1,3,2",
            "Arena history saved once");
        TankDuelData.RecordMatchStart(TankDuelData.PlanArena(DuelArenaCatalog.Scenes.Length), -1);
        Require(PlayerPrefs.Saves == 2 && TankDuelData.SelectedArena == 1 &&
            PlayerPrefs.GetInt("TankDuel.LastBotTank") == 3, "A local duel preserves the last bot");
    }

    private static void Require(bool valid, string check)
    {
        if (!valid) throw new InvalidOperationException("Progress check failed - " + check);
    }
}
