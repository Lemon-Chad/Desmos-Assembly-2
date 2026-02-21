# Desmos Assembly

Desmos Assembly (DASM) is an assembly language I designed for my [Desmos CPU 2](https://www.desmos.com/calculator/529c20be73). 

---

- [Old DASM](#old-dasm)
- [CPU Capabilities](#cpu-capabilities)
- [Examples](#examples)
- [Compiling \& Running](#compiling--running)
- [General Coding](#general-coding)
  - [Comments](#comments)
  - [Variables](#variables)
  - [Registers](#registers)
  - [Labels](#labels)
- [Instructions](#instructions)
  - [Registers](#registers-1)
  - [Math](#math)
  - [Comparisons](#comparisons)
  - [Control Flow](#control-flow)
  - [Stack](#stack)
  - [Display](#display)

---

## Old DASM

You may notice a folder labeled `old-dasm`. This is simply an outdated, and less capable language for my [Desmos CPU 1](https://www.desmos.com/calculator/2ca02e4453). This old CPU relied on a bug in Desmos, regression assignment, and is very unstable. Alongside this, the old assembly language is very tedious to work with as well. This is provided for archival purposes, but will not be documented.

## CPU Capabilities

Essentially, after I did a self-study on how CPU units work, I designed my own CPU architecture from scratch, virtually, using Desmos Graphing Calculator. It features 10 registers, a stack, an x-y indexed RGB output screen, a numerical output display, and an input variable.

The CPU reads instructions from an instruction list, consisting of base 10 numbers. It indexes each digit and reads instructions using only information from the number. For example, `40126` is read as the following:
- Digit 1 is `4`, indicates a comparison instruction.
- Digit 2 is `0`, indicates comparing equivalence.
- Digit 3 and 4 are `1` and `2`, compare registers `1` and `2`.
- Digit 5 is `6`, store the output in digit `6`.
- `40126` means that `r6 = (r1 == r2) ? 1 : 0`.

The CPU is Turing-complete, and as such, any program can be written in DASM and simulated, including DASM itself.

## Examples

There are many examples in the [examples](./examples/) folder, such as a bouncing ball on the display screen, computing fibonnaci numbers, or drawing pictures.

An additional project is the [image converter](./image_converter.py), which takes in an input image, and outputs a `.dasm` file that, when compiled, draws the image onto the output screen.

## Compiling & Running

When running `main.py`, it will ask for a target `.dasm` file. Once compiled, it will output `.dc` file. The `.dc` file contains a Desmos expression, that when pasted into the first line of the [Desmos CPU 2](https://www.desmos.com/calculator/529c20be73), (overwriting the previous `c_{ode}=` expression), will inject the code into the CPU. To run this code, you may hit the green arrow in the graphing calculator. It can be stopped and reset with the red square, and unhalted by the blue circle when it flashes.

## General Coding

### Comments

Similar to most assembly languages, comments are written with `; your comment` and terminated by a newline.

### Variables

You can assign registers or values to variables for easier access using `let`. For example,

`let sp -> r7`

`let w -> 48`

You may also assign blocks of code as "variables". For example,

```
let draw -> {
    cls

    put 255 -> storage

    setrxy x y storage
    setgxy x y storage
    setbxy x y storage
}
```

Now, whenever `draw` is referenced, the block of code it was assigned is inserted in its place. Labels are functional when used in blocks of code, and blocks of code may be reused multiple times, including nesting.

### Registers

There are 10 registers and 1 read-only input register, indexed with `r0...r10`. `r0` is read-only, and an input for the user, accessed by modifying the `in` variable in the graphing calculator.

### Labels

Labels can be defined and read by writing `:label` at any point in the program, but using your label's name instead of `label`, such as `:start`, `:loop`, etc.

## Instructions

### Registers
- `put [number] -> [register]` : Puts the given number into the given register, i.e. `put 512 -> r2` puts the value 512 into the second register.
- `mov [A] -> [B]` : Moves the value from register `A` into register `B`.

### Math
- `add [A] [B] -> [C]` : Puts the sum of the values in registers `A` and `B` into register `C`.
- `sub [A] [B] -> [C]` : Puts the difference of the values in registers `B` and `A` into register `C`. *Note: this is in the order (`%A - %B`, not `%B - %A`)*
- `mul [A] [B] -> [C]` : Puts the product of the values in registers `A` and `B` into register `C`.
- `div [A] [B] -> [C]` : Puts the quotient of the values in registers `B` and `A` into register `C`. *Note: this is in the order (`%A / %B`, not `%B / %A`)*

### Comparisons

- `eq [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A == %B)` in register `C`.
- `lt [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A < %B)` in register `C`.
- `lte [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A <= %B)` in register `C`.
- `gt [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A > %B)` in register `C`.
- `gte [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A >= %B)` in register `C`.
- `and [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A && %B)` in register `C`.
- `or [A] [B] -> [C]` : Compares the values in registers `A` and `B` and puts the truth value of `(%A || %B)` in register `C`.
- `not [A] -> [B]` : Puts the inverse of the truth value of register `A` in register `B`.

### Control Flow

- `jump :label` : Jumps to the specified label instantly.
- `tjump [A] :label` : Jumps to the specified label if the value in register `A` is not zero.
- `fjump [A] :label` : Jumps to the specified label if the value in register `A` is zero.
- `pause` : Halts the program until user unhalts using the button input in the graphing calculator display.

### Stack
- `push [A] -> [B]` : Pushes the value in register `A` into the index in register `B` on the stack.
- `pop [A] -> [B]` : Pops the value in the index in register `A` on the stack into register `B`.

### Display
- `cls` : Clears the screen.
- `setr [A] [B]` : Sets the `%A`th pixel's red value (out of 255) to the value in register `B`.
- `setg [A] [B]` : Sets the `%A`th pixel's green value (out of 255) to the value in register `B`.
- `setb [A] [B]` : Sets the `%A`th pixel's blue value (out of 255) to the value in register `B`.
- `setrxy [A] [B] [C]` : Gets the pixel at the xy coordinates indexed by the values in register `A` (x) and register `B` (y) and sets its red value (out of 255) to the value in register `C`.
- `setgxy [A] [B] [C]` : Gets the pixel at the xy coordinates indexed by the values in register `A` (x) and register `B` (y) and sets its green value (out of 255) to the value in register `C`.
- `setbxy [A] [B] [C]` : Gets the pixel at the xy coordinates indexed by the values in register `A` (x) and register `B` (y) and sets its blue value (out of 255) to the value in register `C`.
