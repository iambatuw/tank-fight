using System;
using System.Collections.Generic;

// Planning a match must not change the saved rotation until the match actually starts.
public readonly struct DuelArenaDraw
{
    public int Index { get; }
    public string Remaining { get; }

    private DuelArenaDraw(int index, string remaining)
    {
        Index = index;
        Remaining = remaining;
    }

    public static DuelArenaDraw? Plan(int count, int previous, string saved, Func<int, int, int> range,
        Predicate<int> available = null)
    {
        if (count < 1) throw new ArgumentOutOfRangeException(nameof(count));

        var bag = new List<int>();
        foreach (string part in (saved ?? "").Split(','))
        {
            if (int.TryParse(part, out int index) && index >= 0 && index < count &&
                index != previous && !bag.Contains(index) && (available == null || available(index)))
                bag.Add(index);
        }

        if (bag.Count == 0)
        {
            for (int i = 0; i < count; i++)
                if (available == null || available(i)) bag.Add(i);
            if (bag.Count == 0) return null;

            for (int i = bag.Count - 1; i > 0; i--)
            {
                int j = range(0, i + 1);
                (bag[i], bag[j]) = (bag[j], bag[i]);
            }
            if (bag.Count > 1 && bag[0] == previous)
            {
                int j = range(1, bag.Count);
                (bag[0], bag[j]) = (bag[j], bag[0]);
            }
        }

        int chosen = bag[0];
        bag.RemoveAt(0);
        return new DuelArenaDraw(chosen, string.Join(",", bag));
    }
}
