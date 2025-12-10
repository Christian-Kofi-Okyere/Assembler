# # Template by Bruce A. Maxwell, 2015
# #
# # implements a simple assembler for the following assembly language
# # 
# # - One instruction or label per line.
# #
# # - Blank lines are ignored.
# #
# # - Comments start with a # as the first character and all subsequent
# # - characters on the line are ignored.
# #
# # - Spaces delimit instruction elements.
# #
# # - A label ends with a colon and must be a single symbol on its own line.
# #
# # - A label can be any single continuous sequence of printable
# # - characters; a colon or space terminates the symbol.
# #
# # - All immediate and address values are given in decimal.
# #
# # - Address values must be positive
# #
# # - Negative immediate values must have a preceeding '-' with no space
# # - between it and the number.
# #

# # Language definition:
# #
# # LOAD D A   - load from address A to destination D
# # LOADA D A  - load using the address register from address A + RE to destination D
# # STORE S A  - store value in S to address A
# # STOREA S A - store using the address register the value in S to address A + RE
# # BRA L      - branch to label A
# # BRAZ L     - branch to label A if the CR zero flag is set
# # BRAN L     - branch to label L if the CR negative flag is set
# # BRAO L     - branch to label L if the CR overflow flag is set
# # BRAC L     - branch to label L if the CR carry flag is set
# # CALL L     - call the routine at label L
# # RETURN     - return from a routine
# # HALT       - execute the halt/exit instruction
# # PUSH S     - push source value S to the stack
# # POP D      - pop form the stack and put in destination D
# # OPORT S    - output to the global port from source S
# # IPORT D    - input from the global port to destination D
# # ADD A B C  - execute C <= A + B
# # SUB A B C  - execute C <= A - B
# # AND A B C  - execute C <= A and B  bitwise
# # OR  A B C  - execute C <= A or B   bitwise
# # XOR A B C  - execute C <= A xor B  bitwise
# # SHIFTL A C - execute C <= A shift left by 1
# # SHIFTR A C - execute C <= A shift right by 1
# # ROTL A C   - execute C <= A rotate left by 1
# # ROTR A C   - execute C <= A rotate right by 1
# # MOVE A C   - execute C <= A where A is a source register
# # MOVEI V C  - execute C <= value V


# # 2-pass assembler
# # pass 1: read through the instructions and put numbers on each instruction location
# #         calculate the label values
# #
# # pass 2: read through the instructions and build the machine instructions
# #

import sys

# converts d to an 8-bit 2-s complement binary value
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
    except:
        print('Invalid decimal number on line %d' % (linenum))
        exit()

    return v

# converts d to an 8-bit unsigned binary value
def dec2bin8(d, linenum):
    if d > 0:
        l = d.bit_length()
        v = "00000000"
        v = v[0:8 - l] + format(d, 'b')
    elif d == 0:
        v = "00000000"
    else:
        print('Invalid address on line %d: value is negative' % (linenum))
        exit()

    return v


# Tokenizes the input data, discarding white space and comments
# returns the tokens as a list of lists, one list for each line.
# The tokenizer also converts each character to lower case.
def tokenize(fp):
    tokens = []

    # start of the file
    fp.seek(0)
    lines = fp.readlines()

    # strip white space and comments from each line
    for line in lines:
        ls = line.strip()
        uls = ''
        for c in ls:
            if c != '#':
                uls = uls + c
            else:
                break

        # skip blank lines
        if len(uls) == 0:
            continue

        # split on white space
        words = uls.split()
        newwords = []
        for word in words:
            newwords.append(word.lower())
        tokens.append(newwords)
    return tokens


def pass1(tokens):
    line_num = 0
    labels = {}

    # Create a copy of the tokens list to avoid modifying it while iterating
    tokens_copy = list(tokens)

    for token in tokens_copy:
        if token[0].endswith(':'):
            label = token[0][:-1]
            if label not in labels:
                labels[label] = line_num
            else:
                print("Error: Duplicate Labels => " + label)
                exit()
            tokens.remove(token)
        else:
            line_num += 1

    return labels


def pass2( tokens, labels ):
    #creates dictionaries for the tables; lettered A through E
    tableB = { "ra" : "000", "rb" : "001","rc" : "010", "rd" : "011", "re" : "100", "sp" : "101"}
    tableC = {"ra" : "000", "rb" : "001", "rc" : "010", "rd" : "011", "re" : "100", "sp" : "101", "pc" : "110", "cr" : "111"}
    tableD = {"ra" : "000", "rb" : "001", "rc" : "010", "rd" : "011", "re" : "100", "sp" : "101", "pc" : "110", "cr" : "111"}
    tableE = { "ra" : "000", "rb" : "001", "rc" : "010", "rd" : "011", "re" : "100", "sp" : "101", "zeros" : "110", "ones" : "111"}

    toReturn = []  # variable for the instruction generated from a token

    # generates the correct binary instruction for each token, considering operations of the cpu
    for token in tokens: 
        if token[0] == 'load': 
            instruction = "00000" + tableB[token[1]] + dec2bin8(int(token[2],0))
        elif token[0] == 'loada': 
            instruction = "00001" + tableB[token[1]] + dec2bin8(int(token[2], 0))
        elif token[0] == 'store': 
            instruction = "00000" + tableB[token[1]] + dec2bin8(int(token[2], 0))
        elif token[0] == 'storea': 
            instruction = "00001" + tableB[token[1]] + dec2bin8(int(token[2], 0))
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
            instruction = "00110100" + dec2bin8(labels[token[1]],0)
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
            instruction = "1010" + tableE[token[1]] + tableE[token[2]] +"000" + tableB[token[3]]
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
            instruction = "11111" + dec2comp8(int(token[1]),0) + tableB[token[2]]
        else:
            instruction = " "
        toReturn.append(instruction)
    return toReturn


def main(argv):
    if len(argv) < 3:
        print('Usage: python %s <filename> <output_filename>' % (argv[0]))
        exit()

    fp = open(argv[1], 'r')
    tokens = tokenize(fp)
    fp.close()

    labels = pass1(tokens)
    machine_instructions = pass2(tokens, labels)

    output_file = open(argv[2] + ".mif", "w+")
    output_file.write("-- program memory file for project_"+str(argv[1])+"\n")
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


if __name__ == "__main__":
    main(sys.argv)