from readers.ucs_reader import read_ucs
from functions.compare_pn import compare_pn_in_ucs

def main():
    ucs_path = r"C:\Firdaous\pro\Stage\docs\V8E2-14334-ZLA_2.ucs"

    ucs = read_ucs(ucs_path)

    pn1 = "164M03010"
    pn2 = "164M03010"  # change for test

    diffs = compare_pn_in_ucs(ucs, pn1, pn2)

    print("Total differences:", len(diffs))
    for d in diffs[:20]:
        print(d)

if __name__ == "__main__":
    main()