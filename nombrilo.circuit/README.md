# Nombrilo circuit file — format `nombrilo.circuit`, version 1

A nombrilo circuit file stores a Boolean circuit made of AND, OR, XOR and
at-least-k gates. It also stores names attached to literals and the probability
that each input is true.

## Container

The file is a standard safetensors container, so any safetensors reader can
open it. It has three parts, in order:

1. **Header length:** 8 bytes holding N, an unsigned 64-bit little-endian
   integer.
2. **Header:** N bytes of UTF-8 JSON, which may be padded with trailing spaces.
3. **Data:** the raw bytes of the arrays.

The header maps each array's name to three fields:

- **`dtype`:** the element type.
- **`shape`:** a list with one entry, the element count.
- **`data_offsets`:** the array's start and end byte, counted from the start of
  the data section.

The header's `__metadata__` entry holds three strings:

| key          | value                                      |
|--------------|--------------------------------------------|
| `format`     | `"nombrilo.circuit"`                       |
| `version`    | `"1"`                                      |
| `base_count` | the number of inputs B, written in decimal |

Every number in the data is little-endian.

## Variables and literals

Variables are numbered:

- **Variable 0** is the constant.
- **Variables 1 to B** are the inputs.
- **Variable B + 1 + i** is the output of gate i, where gates are numbered
  from 0.

A **literal** refers to a variable either as it is or negated. Literal `2v + 1`
means v, and `2v` means not v. So literal 1 is TRUE and literal 0 is FALSE.

## Arrays

There are G gates.

| array       | type    | length     | contents |
|-------------|---------|------------|----------|
| `operators` | uint32  | G          | gate i's operator code (see below) |
| `offsets`   | uint32  | G + 1      | gate i's children are `children[offsets[i]]` up to, but not including, `children[offsets[i+1]]` |
| `children`  | uint32  | any        | the child literals of every gate, one gate after another |
| `names`     | uint8   | any        | the names' UTF-8 bytes, separated by NUL |
| `name_lits` | uint32  | name count | the literal each name refers to, in the same order as `names` |
| `weights`   | float64 | B          | the probability that input v is true, at position v − 1 |

`offsets` starts at 0, never decreases, and ends at the length of `children`.

Names are unique. `names` and `name_lits` are either both present or both
absent; they are absent when the circuit has no names.

## Gate semantics

Let n be a gate's number of children and c the number of those children that
are true.

| code         | operator   | true when |
|--------------|------------|-----------|
| `0`          | AND        | c = n     |
| `1`          | OR         | c ≥ 1     |
| `0xFFFFFFFF` | XOR        | c is odd  |
| any other k  | at-least-k | c ≥ k     |

Every child literal refers to a variable numbered lower than its gate's own.
Evaluating the gates in file order is therefore enough to compute the whole
circuit.

## Names

A name is true exactly when its literal is true. A name can refer to a gate,
an input, a negated literal or a constant, and one variable can carry several
names.

The file does not record which gates are outputs.
