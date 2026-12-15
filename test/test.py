from readers.ucs_reader import read_ucs
from readers.cs_reader import read_cs_ucscmp
from functions.create_cs import create_cs_from_ucs
from export.excel_export import export_cs_generated

def main():

    ucs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.ucs"
    cs_template_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.cs (from UCS_Cmpare).xlsx"

    # lecture UCS
    ucs = read_ucs(ucs_path)

    # lecture CS template
    cs_template, meta = read_cs_ucscmp(cs_template_path)

    # génération CS
    generated = create_cs_from_ucs(ucs, cs_template)

    print("\n===== RESULTATS =====\n")

    print("Generated Wires:", len(generated["Wires"]))
    print("Generated Splices:", len(generated["Splices"]))
    print("Generated Multicores:", len(generated["Multicores"]))
    print("Generated Tubes:", len(generated["Tubes"]))
    print("Generated Doublings:", len(generated["Doublings"]))

    print("\n===== EXEMPLE WIRE =====")

    example_wire = generated["Wires"][0]

    for k in list(example_wire.keys())[:15]:
        print(k, "=", example_wire[k])

    print("\n===== VERIFICATION COLOR =====")

    for w in generated["Wires"][:10]:
        print(
            w.get("Wire name"),
            " | Color1 =", w.get("Color_1"),
            " | Color2 =", w.get("Color_2")
        )

if __name__ == "__main__":
    main()from readers.ucs_reader import read_ucs
from readers.cs_reader import read_cs_ucscmp
from functions.create_cs import create_cs_from_ucs
from export.excel_export import export_cs_generated

def main():

    ucs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.ucs"
    cs_template_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.cs (from UCS_Cmpare).xlsx"

    output_path = r"C:\Firdaous\pro\Stage 2\ucs_cs_tool_v2\CS_RESULT.xlsx"

    # lecture UCS
    ucs = read_ucs(ucs_path)

    # lecture CS template
    cs_template, meta = read_cs_ucscmp(cs_template_path)

    # génération CS
    generated = create_cs_from_ucs(ucs, cs_template)

    # export Excel
    export_cs_generated(output_path, generated, cs_template)

    print("\nExcel généré ici :")
    print(output_path)

if __name__ == "__main__":
    main()