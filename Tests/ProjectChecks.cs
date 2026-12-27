using System;
using System.Buffers.Binary;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text;
using System.Text.Json;

internal static class ProjectChecks
{
    public static void CheckScenes()
    {
        byte[] settings = File.ReadAllBytes("ProjectSettings/EditorBuildSettings.asset");
        var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
        foreach (string scene in DuelArenaCatalog.Scenes)
        {
            string path = DuelArenaCatalog.ScenePath(scene);
            Require(names.Add(scene), $"Aynı sahne iki kez kayıtlı — {scene}");
            Require(settings.AsSpan().IndexOf(Encoding.UTF8.GetBytes(path)) >= 0,
                $"Derleme ayarlarında sahne yolu bulunamadı — {path}");
            Require(File.Exists(path + ".meta"), $"Sahne meta dosyası eksik — {path}");
            using var file = File.OpenRead(path);
            Span<byte> header = new byte[32];
            file.ReadExactly(header);
            if (header.StartsWith("%YAML"u8)) continue;

            // Unity binary scene format 22+ stores the byte length at offset 24.
            // A line-ending conversion can corrupt a scene while leaving the name intact.
            uint version = BinaryPrimitives.ReadUInt32BigEndian(header[8..]);
            long length = BinaryPrimitives.ReadInt64BigEndian(header[24..]);
            Require(version >= 22 && length == file.Length, $"Sahne başlığı veya uzunluğu bozuk — {path}");
        }
        Require(names.Contains(DuelArenaCatalog.Arctic), "Kutup İstasyonu katalogda yok");
    }

    public static void CheckControls()
    {
        using var actions = JsonDocument.Parse(File.ReadAllBytes("Assets/_Tanks/Settings/Tank_Actions.inputactions"));
        var root = actions.RootElement;
        var player = root.GetProperty("maps").EnumerateArray().Single(m => m.GetProperty("name").GetString() == "Player");
        var bindings = player.GetProperty("bindings").EnumerateArray().ToArray();
        CheckKeyboard("KeyboardLeft", "w", "s", "a", "d", "space");
        CheckKeyboard("KeyboardRight", "upArrow", "downArrow", "leftArrow", "rightArrow", "enter");

        void CheckKeyboard(string group, string up, string down, string left, string right, string fire)
        {
            Require(root.GetProperty("controlSchemes").EnumerateArray().Any(s =>
                s.GetProperty("name").GetString() == group && s.GetProperty("bindingGroup").GetString() == group),
                $"Kontrol şeması eksik — {group}");
            var expected = new HashSet<(string action, string part, string path)>
            {
                ("Vertical", "positive", $"<Keyboard>/{up}"),
                ("Vertical", "negative", $"<Keyboard>/{down}"),
                ("Horizontal", "negative", $"<Keyboard>/{left}"),
                ("Horizontal", "positive", $"<Keyboard>/{right}"),
                ("Fire", "", $"<Keyboard>/{fire}"),
                ("Pause", "", "<Keyboard>/escape")
            };
            foreach (var binding in bindings)
            {
                string path = binding.GetProperty("path").GetString();
                if (!path.StartsWith("<Keyboard>/", StringComparison.Ordinal)) continue;
                if (!binding.GetProperty("groups").GetString().Split(';').Contains(group)) continue;
                string action = binding.GetProperty("action").GetString();
                if (action is not ("Vertical" or "Horizontal" or "Fire" or "Pause")) continue;
                Require(expected.Remove((action, binding.GetProperty("name").GetString(), path)),
                    $"Beklenmeyen veya yinelenen tuş — {group} {action} {path}");
            }
            Require(expected.Count == 0, $"Eksik tuşlar — {group} {string.Join(", ", expected)}");
        }
    }

    private static void Require(bool valid, string message)
    {
        if (!valid) throw new InvalidDataException(message);
    }
}
