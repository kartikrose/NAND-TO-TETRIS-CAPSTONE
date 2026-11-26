import sys

PREDEFINED = {
    "SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
    "SCREEN": 16384, "KBD": 24576
}

for i in range(16):
    PREDEFINED[f"R{i}"] = i

DEST = {
    "": "000", "M": "001", "D": "010", "MD": "011",
    "A": "100", "AM": "101", "AD": "110", "AMD": "111"
}

JUMP = {
    "": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
    "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"
}

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "M": "1110000",
    "!D": "0001101", "!A": "0110001", "!M": "1110001",
    "-D": "0001111", "-A": "0110011", "-M": "1110011",
    "D+1": "0011111", "A+1": "0110111", "M+1": "1110111",
    "D-1": "0001110", "A-1": "0110010", "M-1": "1110010",
    "D+A": "0000010", "D+M": "1000010",
    "D-A": "0010011", "D-M": "1010011",
    "A-D": "0000111", "M-D": "1000111",
    "D&A": "0000000", "D&M": "1000000",
    "D|A": "0010101", "D|M": "1010101"
}


def assemble(filename):
    with open(filename, "r") as f:
        lines = f.readlines()

    cleaned = []
    for line_number, line in enumerate(lines, 1):
        line = line.split("//")[0].strip()
        if line:
            cleaned.append((line_number, line))

    symbols = PREDEFINED.copy()
    instructions = []
    rom_address = 0

    for line_number, line in cleaned:
        if line.startswith("(") and line.endswith(")"):
            label = line[1:-1]
            if not label or label in symbols:
                print(f"Line {line_number}: invalid or duplicate label")
                sys.exit(1)
            symbols[label] = rom_address
        else:
            instructions.append((line_number, line))
            rom_address += 1

    next_variable = 16
    machine_code = []

    for line_number, line in instructions:
        try:
            if line.startswith("@"):
                value = line[1:]

                if value.isdigit():
                    address = int(value)
                else:
                    if value not in symbols:
                        symbols[value] = next_variable
                        next_variable += 1
                    address = symbols[value]

                if not 0 <= address <= 32767:
                    raise ValueError("address out of range")

                machine_code.append(format(address, "016b"))

            else:
                dest = ""
                jump = ""

                if "=" in line:
                    dest, line = line.split("=", 1)

                if ";" in line:
                    comp, jump = line.split(";", 1)
                else:
                    comp = line

                if dest not in DEST:
                    raise ValueError("invalid destination")
                if comp not in COMP:
                    raise ValueError("invalid computation")
                if jump not in JUMP:
                    raise ValueError("invalid jump")

                code = "111" + COMP[comp] + DEST[dest] + JUMP[jump]
                machine_code.append(code)

        except Exception:
            print(f"Line {line_number}: invalid instruction")
            sys.exit(1)

    output_file = filename.rsplit(".", 1)[0] + ".hack"

    with open(output_file, "w") as f:
        f.write("\n".join(machine_code) + "\n")

    print(f"Successfully assembled: {output_file}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python3 assembler.py filename.asm")
    else:
        assemble(sys.argv[1])