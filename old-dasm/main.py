import sys
import time

_iota = 0


def iota() -> int:
    global _iota
    _iota += 1
    return _iota


class TokenType:
    LABEL = "label"
    COMMAND = "command"
    NUMBER = "literal"
    REGISTER = "register"


class Token:
    tokenType: int
    value: str
    line: int

    def __init__(self, tokenType: int, value: str, line: int):
        self.tokenType = tokenType
        self.value = value
        self.line = line

    def __repr__(self):
        if self.tokenType == TokenType.LABEL:
            return ":" + self.value
        elif self.tokenType == TokenType.COMMAND:
            return "(" + self.value + ")"
        elif self.tokenType == TokenType.NUMBER:
            return "[" + self.value + "]"
        elif self.tokenType == TokenType.REGISTER:
            return "{" + self.value + "}"

        return str(self.tokenType) + " : " + self.value


def lex(text: str) -> list:
    tokens = []
    i = 0
    line = 1
    is_register = False
    while i < len(text):
        was_register = is_register
        is_register = False

        is_label = False
        while i < len(text) and text[i] == "\n":
            i += 1
            line += 1

        if i >= len(text):
            break

        if text[i] == ":":
            i += 1
            is_label = True

        if i >= len(text):
            break

        if text[i].isalpha():
            ident = ""
            while i < len(text) and text[i].isalpha():
                ident += text[i]
                i += 1
            if ident.lower() == "r" and not is_label:
                is_register = True
                continue
            tok = Token(TokenType.LABEL if is_label else TokenType.COMMAND, ident, line)
            tokens.append(tok)
            continue
        elif text[i].isdigit():
            dig = ""
            while i < len(text) and text[i].isdigit():
                dig += text[i]
                i += 1
            tok = Token(TokenType.REGISTER if was_register else TokenType.NUMBER, dig, line)
            tokens.append(tok)
            continue
        elif text[i] == ";":
            while i < len(text) and text[i] != "\n":
                i += 1
        else:
            i += 1
    return tokens


def get_argc(cmd: str) -> list:
    cmap = {
        ("put", "tjump", "fjump"): [TokenType.REGISTER, TokenType.NUMBER],
        ("mov",): [TokenType.REGISTER, TokenType.REGISTER],
        ("pop", "push",): [TokenType.REGISTER],
        ("jump",): [TokenType.NUMBER],
        ("add", "sub", "mul", "div",
         "input",
         "eq", "lt", "gt", "lte", "gte", "and", "or", "not"): []
    }

    for key in cmap:
        if cmd in key:
            return cmap[key]
    return None


def compile_command(cmd: str, *args) -> str:
    number_ops = ["add", "sub", "mul", "div"]
    condition_ops = ["eq", "lt", "gt", "lte", "gte", "and", "or", "not"]
    if cmd == "put":
        return str(100 + args[0]) + str(args[1])
    elif cmd == "mov":
        return str(1100 + 10 * args[1] + args[0])
    elif cmd in number_ops:
        return str(number_ops.index(cmd) + 20)
    elif cmd == "input":
        return "12"
    elif cmd == "push":
        return str(130 + args[0])
    elif cmd == "pop":
        return str(140 + args[0])
    elif cmd == "jump":
        return "30" + str(args[0])
    elif cmd == "tjump":
        return str(310 + args[0]) + str(args[1])
    elif cmd == "fjump":
        return str(320 + args[0]) + str(args[1])
    elif cmd in condition_ops:
        return str(40 + condition_ops.index(cmd))
    return None
    


def match(a, b):
    if a is b:
        return True
    if a is TokenType.LABEL and b is TokenType.NUMBER:
        return True
    if a is TokenType.NUMBER and b is TokenType.LABEL:
        return True
    return False


def generate(tokens: list) -> str:
    labels = {}
    patches = []
    calls = []
    i = 0
    while i < len(tokens):
        current = tokens[i]
        if current.tokenType == TokenType.LABEL:
            labels[current.value] = len(calls) + 1
            i += 1
            continue
        elif current.tokenType == TokenType.COMMAND:
            i += 1
            argc = get_argc(current.value)
            if argc is None:
                print("Error: unknown command %s on line %s" % (current.value, current.line), file=sys.stderr)
                exit(1)
            args: list = []
            for j in range(len(argc)):
                if i >= len(tokens):
                    print("Error: expected %s arguments on line %s" % (argc, current.line), file=sys.stderr)
                    exit(1)

                token = tokens[i]
                if not match(token.tokenType, argc[j]):
                    print("Error: expected %s, got %s for argument %s of %s on line %s" % (argc[j], token.tokenType, j, current.value, token.line))
                    exit(1)

                arg = None
            
                if token.tokenType == TokenType.LABEL:
                    arg = ":" + token.value + "#"
                    patches.append((
                        token,
                        len(calls)
                    ))

                elif token.tokenType == TokenType.NUMBER or token.tokenType == TokenType.REGISTER:
                    arg = int(token.value)
                
                else:
                    print("Error: unknown argument %s on line %s" % (current, current.line), file=sys.stderr)
                    exit(1)
                
                args.append(arg)
                i += 1
            calls.append(compile_command(current.value, *args))

        else:
            print("Error: unexpected token %s on line %s" % (current, current), file=sys.stderr)
            exit(1)

    for patch in patches:
        token = patch[0]
        if token.value not in labels:
            print("Error: unknown label %s on line %s" % (token.value, token.line), file=sys.stderr)
            exit(1)
        
        i = patch[1]
        jump = labels[token.value]
        calls[i] = calls[i].replace(":" + token.value + "#", str(jump))

    return "c_{ode}=\\left[" + ",".join(calls) + "\\right]"


def varFormat(name: str) -> str:
    if len(name) > 1:
        return name[0] + "_{" + name[1:] + "}"
    return name


def call(name: str, *args: list) -> str:
    return varFormat(name) + "\\left(" + ",".join([
        str(x)
        for x in args
    ]) + "\\right)"


def compile(name: str):
    with open(name, "r") as f:
        script = f.read()
    tks: list = lex(script)
    code: str = generate(tks)
    with open(name[:name.rfind(".")] + ".dc", "w+") as f:
        f.write(code)


def main():
    target = input("Enter a .dasm file to compile: ")
    if not target.endswith(".dasm"):
        print("Error: file must be a .dasm file", file=sys.stderr)
        exit(1)
    start = time.time()
    compile(target)
    end = time.time()
    elapsed = round(1000 * (end - start), 2)
    print("Compiled in %sms" % elapsed)
    exit(0)


if __name__ == '__main__':
    main()
