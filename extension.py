# Name: Christian Okyere
# Project8


import sys

def dec2comp8(d, linenum):
    try:
        if d > 0:
            l = d.bit_length()
            v = "00000000"
            v = v[0:8 - l] + format(d, 'b')
        elif d < 0:
            dt = 128 + d
            l = dt.bit_length()
            v = "10000000"
            v = v[0:8 - l] + format(dt, 'b')[:]
        else:
            v = "00000000"
    except Exception as e:
        print(f'Error converting decimal to 8-bit 2s complement binary on line {linenum}: {e}')
        exit()

    return v

def dec2bin8(d, linenum):
    try:
        if d > 0:
            l = d.bit_length()
            v = "00000000"
            v = v[0:8 - l] + format(d, 'b')
        elif d == 0:
            v = "00000000"
        else:
            raise ValueError("Negative value not allowed")
    except Exception as e:
        print(f'Error converting decimal to 8-bit unsigned binary on line {linenum}: {e}')
        exit()

    return v

def tokenize(fp):
    tokens = []

    fp.seek(0)
    lines = fp.readlines()

    for line_num, line in enumerate(lines, start=1):
        ls = line.strip()
        uls = ''
        for c in ls:
            if c != '#':
                uls = uls + c
            else:
                break

        if len(uls) == 0:
            continue

        words = uls.split()
        newwords = []
        for word in words:
            newwords.append(word.lower())
        tokens.append(newwords)
    return tokens

def pass1(tokens):
    line_num = 0
    labels = {}

    tokens_copy = list(tokens)

    for token in tokens_copy:
        if token[0].endswith(':'):
            label = token[0][:-1]
            if label not in labels:
                labels[label] = line_num
            else:
                print(f"Error: Duplicate Labels => {label}")
                exit()
            tokens.remove(token)
        else:
            line_num += 1

    return labels

def pass2(tokens, labels):
    tableB = {"ra": "000", "rb": "001", "rc": "010", "rd": "011", "re": "100", "sp": "101"}
    tableC = {"ra": "000", "rb": "001", "rc": "010", "rd": "011", "re": "100", "sp": "101", "pc": "110", "cr": "111"}
    tableD = {"ra": "000", "rb": "001", "rc": "010", "rd": "011", "re": "100", "sp": "101", "pc": "110", "cr": "111"}
    tableE = {"ra": "000", "rb": "001", "rc": "010", "rd": "011", "re": "100", "sp": "101", "zeros": "110", "ones": "111"}

    toReturn = []

    for token in tokens:
        try:
            if token[0] == 'load':
                instruction = "00000" + tableB[token[1]] + dec2bin8(int(token[2], 0), 0)
            elif token[0] == 'loada':
                instruction = "00001" + tableB[token[1]] + dec2bin8(int(token[2], 0), 0)
            elif token[0] == 'store':
                instruction = "00000" + tableB[token[1]] + dec2bin8(int(token[2], 0), 0)
            elif token[0] == 'storea':
                instruction = "00001" + tableB[token[1]] + dec2bin8(int(token[2], 0), 0)
            elif token[0] == 'bra':
                instruction = "00100000" + dec2bin8(labels[token[1]], 0)
            elif token[0] == 'braz':
                instruction = "00110000" + dec2bin8(labels[token[1]], 0)
            elif token[0] == 'brao':
                instruction = "00110001" + dec2bin8(labels[token[1]], 0)
            elif token[0] == 'bran':
                instruction = "00110010" + dec2bin8(labels[token[1]], 0)
            elif token[0] == 'brac':
                instruction = "00110011" + dec2bin8(labels[token[1]], 0)
            elif token[0] == 'call':
                instruction = "00110100" + dec2bin8(labels[token[1]], 0)
            elif token[0] == 'return':
                instruction = "0011100000000000"
            elif token[0] == 'halt':
                instruction = "0011110000000000"
            elif token[0] == 'push':
                instruction = "0100" + tableC[token[1]] + "000000000"
            elif token[0] == 'pop':
                instruction = "0101" + tableC[token[1]] + "000000000"
            elif token[0] == 'oport':
                instruction = "0110" + tableD[token[1]] + "000000000"
            elif token[0] == 'iport':
                instruction = "0111" + tableB[token[1]] + "000000000"
            elif token[0] == 'add':
                instruction = "1000" + tableE[token[1]] + tableE[token[2]] + "000" + tableB[token[3]]
            elif token[0] == 'sub':
                instruction = "1001" + tableE[token[1]] + tableE[token[2]] + "000" + tableB[token[3]]
            elif token[0] == 'and':
                instruction = "1010" + tableE[token[1]] + tableE[token[2]] + "000" + tableB[token[3]]
            elif token[0] == 'or':
                instruction = "1011" + tableE[token[1]] + tableE[token[2]] + "000" + tableB[token[3]]
            elif token[0] == 'xor':
                instruction = "1100" + tableE[token[1]] + tableE[token[2]] + "000" + tableB[token[3]]
            elif token[0] == 'shiftl':
                instruction = "11010" + tableE[token[1]] + "00000" + tableB[token[2]]
            elif token[0] == 'shiftr':
                instruction = "11011" + tableE[token[1]] + "00000" + tableB[token[2]]
            elif token[0] == 'rotl':
                instruction = "11100" + tableE[token[1]] + "00000" + tableB[token[2]]
            elif token[0] == 'rotr':
                instruction = "11101" + tableE[token[1]] + "00000" + tableB[token[2]]
            elif token[0] == 'move':
                instruction = "11110" + tableE[token[1]] + "00000" + tableB[token[2]]
            elif token[0] == 'movei':
                instruction = "11111" + dec2comp8(int(token[1]), 0) + tableB[token[2]]
            else:
                raise ValueError("Invalid instruction")

            toReturn.append(instruction)

        except Exception as e:
            print(f'Error generating instruction from token on line {tokens.index(token) + 1}: {e}')
            exit()

    return toReturn

def main(argv):
    if len(argv) < 3:
        print('Usage: python %s <filename> <output_filename>' % (argv[0]))
        exit()

    try:
        fp = open(argv[1], 'r')
        tokens = tokenize(fp)
        fp.close()

        labels = pass1(tokens)
        machine_instructions = pass2(tokens, labels)

        output_file = open(argv[2] + ".mif", "w+")
        output_file.write("-- program memory file for project_" + str(argv[1]) + "\n")
        output_file.write("DEPTH = 256;\n")
        output_file.write("WIDTH = 16;\n")
        output_file.write("ADDRESS_RADIX = HEX;\n")
        output_file.write("DATA_RADIX = BIN;\n")
        output_file.write("CONTENT\n")
        output_file.write("BEGIN\n")

        for i, instruction in enumerate(machine_instructions):
            output_file.write("%02X : %s;\n" % (i, instruction))

        output_file.write("[%02X..FF] : 1111111111111111;\n" % (i + 1))
        output_file.write("END")
        output_file.close()

        print(f"Machine code generated successfully in {argv[2]}.mif")

    except Exception as e:
        print(f'Error: {e}')

if __name__ == "__main__":
    main(sys.argv)
