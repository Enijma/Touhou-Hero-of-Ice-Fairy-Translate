using System;
using System.IO;
using System.Linq;
using ICSharpCode.Decompiler;
using ICSharpCode.Decompiler.CSharp;

class Program {
    static void Main(string[] args) {
        string dllPath = @"Touhou Hero of Ice Fairy_Data\Managed\Assembly-CSharp.dll";
        var decompiler = new CSharpDecompiler(dllPath, new DecompilerSettings());
        string query = args.Length > 0 ? args[0] : "TransImage";

        if (args.Length > 1 && args[0] == "--search") {
            string term = args[1];
            foreach (var type in decompiler.TypeSystem.MainModule.TypeDefinitions) {
                foreach (var m in type.Methods) {
                    try {
                        string code = decompiler.DecompileAsString(m.MetadataToken);
                        if (code.Contains(term, StringComparison.OrdinalIgnoreCase)) {
                            Console.WriteLine($"=== Match in: {type.FullName}.{m.Name} ===");
                            Console.WriteLine(code);
                            Console.WriteLine("---------------------------------------------");
                        }
                    } catch {}
                }
            }
            return;
        }

        foreach (var type in decompiler.TypeSystem.MainModule.TypeDefinitions) {
            if (type.Name.Equals(query, StringComparison.OrdinalIgnoreCase) || type.FullName.Equals(query, StringComparison.OrdinalIgnoreCase)) {
                Console.WriteLine($"=== Type: {type.FullName} ===");
                Console.WriteLine(decompiler.DecompileTypeAsString(type.FullTypeName));
                return;
            }
        }
        foreach (var type in decompiler.TypeSystem.MainModule.TypeDefinitions) {
            if (type.FullName.Contains(query, StringComparison.OrdinalIgnoreCase)) {
                Console.WriteLine($"=== Type: {type.FullName} ===");
                Console.WriteLine(decompiler.DecompileTypeAsString(type.FullTypeName));
                continue;
            }
            foreach (var m in type.Methods) {
                if (m.Name.Contains(query, StringComparison.OrdinalIgnoreCase)) {
                    Console.WriteLine($"=== Method: {type.FullName}.{m.Name} ===");
                    Console.WriteLine(decompiler.DecompileAsString(m.MetadataToken));
                }
            }
        }
    }
}
