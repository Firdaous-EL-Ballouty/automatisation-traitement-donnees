from readers.ucs_reader import read_ucs
from readers.cs_reader import read_cs_ucscmp
from functions.validate_ucs_cs import validate_ucs_vs_cs

def main():
    ucs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.ucs"
    cs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.cs (from UCS_Cmpare).xlsx"

    ucs = read_ucs(ucs_path)
    cs, meta = read_cs_ucscmp(cs_path)

    diffs = validate_ucs_vs_cs(ucs, cs)

    print("Total diffs:", len(diffs))
    for d in diffs[:20]:
        print(d)

if __name__ == "__main__":
    main()