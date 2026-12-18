using System;
using System.IO;
using System.Reflection;

class Program {
    static void Main() {
        byte[] raw = File.ReadAllBytes(@"Touhou Hero of Ice Fairy_Data\Managed\Assembly-CSharp.dll");
        Assembly asm = Assembly.Load(raw);
        foreach (Type t in asm.GetTypes()) {
            if (t.Name.IndexOf("Board", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.Name.IndexOf("Graffiti", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.Name.IndexOf("Doodle", StringComparison.OrdinalIgnoreCase) >= 0 ||
                t.Name.IndexOf("Train", StringComparison.OrdinalIgnoreCase) >= 0) {
                Console.WriteLine(t.FullName);
            }
        }
    }
}
