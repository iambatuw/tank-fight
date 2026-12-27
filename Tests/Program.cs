using System;

var checks = new (string name, Action run)[]
{
    ("Sahne dosyaları", ProjectChecks.CheckScenes),
    ("Kontrol tuşları", ProjectChecks.CheckControls),
    ("Kar sürüşü ve frenleme", SnowTractionChecks.Run),
    ("Bot hedef takibi", TargetTrailChecks.Run),
    ("Altın ve garaj kayıtları", ProgressChecks.CheckGarage),
    ("Maç geçmişi", ProgressChecks.CheckMatchHistory),
    ("Arena sırası", DuelArenaDrawChecks.Run),
    ("Maç ve menü geçişleri", DuelSceneTransitionChecks.Run)
};

int failures = 0;
foreach (var check in checks)
{
    try
    {
        check.run();
        Console.WriteLine($"[OK] {check.name}");
    }
    catch (Exception error)
    {
        failures++;
        Console.Error.WriteLine($"[HATA] {check.name}\n{error}");
    }
}
return failures == 0 ? 0 : 1;
