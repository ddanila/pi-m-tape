# What the 1978 command book changes for PI-M

Run `python3 check_commands.py` from the repository root. Locations such
as 08F8 refer to XM words. CPU memory addresses count bytes. References
below link to the [1978 scan](s5-12/commands.pdf) or its
[Russian reading edition](s5-12/commands.md).

## Which task can run the code?

[Pages 20–23](s5-12/commands.pdf#page=12) assign each task a bank of
16 registers. Register r of task t starts at byte 32t + 2r in decimal.
The two actual writes at 08F8 go to 0018 and 001A. The instructions
at 0903 and 0906 consume RC and RD without an intervening reload from
these locations. **Only task 0** gives this alias in the documented
layout. A different task would need extra copying by the absent host.
The С5-21 core restricts memory access to the current registers and
reserves R3 for a microprogram base (pp. 20, 28, 63–64). PI-M uses
R3 repeatedly as a device parameter. A shared start PC of 1000 alone
is poor evidence for that machine.

Using the [independently tested load base](mpss/RECONSTRUCTION.md#where-the-overlays-run),
we get the following overlaps, counting the complete loaded blocks
including padding. The task numbers are decimal.

| Slot | Loaded bytes inclusive | Words in task banks 1 through 7 |
| --- | --- | --- |
| 1 | 0020–006B | 16, 16, 6, 0, 0, 0, 0 |
| 2 | 0020–007F | 16, 16, 16, 0, 0, 0, 0 |
| 7 | 0020–007B | 16, 16, 14, 0, 0, 0, 0 |
| 9 | 0020–00AF | 16, 16, 16, 16, 8, 0, 0 |
| 13 | 0020–004F | 16, 8, 0, 0, 0, 0, 0 |
| 14 | 0020–00D3 | 16, 16, 16, 16, 16, 10, 0 |

All six leave **00D4–00FF** free. This is six spare words followed by
one complete bank, task 7 at 00E0–00FF. A resident that needs an intact
second bank throughout can use task 7. Other banks would require
different scheduling, restricted register use, or a save/restore scheme.
In a dump, look for a handler PC at 00E0, interrupted-task state at
00E2 and protection at 00E4. These are candidate RAM addresses, not
inferred ROM entry points.

Table 4 calls R1 and R2 the interrupted-task and protection registers.
The tape uses them for data and links. On a task switch the machine
saves state into the incoming R1 and combines its R2 with task 0's R2
for the interrupt mask ([pp. 47–49](s5-12/commands.pdf#page=25)).
Thus resuming a task and protecting its live values are real constraints.
Do not assume asynchronous interrupts are enabled while an overlay runs.
No overlay sets up the other task's bank or establishes an interrupt policy.

## A loader that fits, as an experiment

[Теплицкий, Чуглазов and Фельд, 1983](ep/1983-3/53-54.md) describe
a Д3-28 bench with task 0 waiting and task 7 servicing transfers.
Its 256-step PROM program starts at what the paper calls step 1000.
Neither the address units nor the radix of that statement establish
identity with PI-M's byte PC 1000. The paper's task 0 is a wait loop.
Our experiment repurposes it for an overlay after loading.

The test builds six separate RAM images using the paper's 90/A0 address
commands (low byte first), B0 write and C0 read with postincrement, and
D0 start. Words themselves travel **high byte first** at successive memory
addresses ([p. 22](s5-12/commands.pdf#page=13)). The handler's R6 pointer
lives in the same RAM at 00EC. All 318 words survive loading and readback
across the six trials. Starting task 0 installs 0020 at 0000. The test
stops there. It models neither the electrical handshake nor a film reader.
There is no evidence for assigning these five command codes to film rows.

The [1979 editor paper](ep/1979-6/29-33.md) describes separate treatment
of relative branch increments and absolute address constants. The
author's workflow required checking the latter after a move. On PI-M
the 37 relative branches remain local at any valid common placement.
The only four literal local call operands are at 0826, 082C, 0832 and
083A. Moving them together restores the recorder in the placement test.
The editor also used punched tapes at several translation stages. This
alone does not identify a stage or encoding for the PI-M step records.

## Numerical and I/O checks

- [Pages 29–35](s5-12/commands.pdf#page=16) distinguish overflow from
  positive and negative even when the wrapped word has a sign. We check
  both printed displacement examples and both outcomes of every conditional
  branch site plus all unconditional branches. At 0953 overflow selects
  negation. At 095E it selects the pass path. See the [boundary example](../ALGORITHM.md#9-block-0920-take-samples-or-compare-with-a-limit).
- [Pages 52–54](s5-12/commands.pdf#page=28) place the divisor in the
  first word's register field and the dividend in the second word's.
  Thus 0DC1 00D0 produces RD/RC in RD. Then 0D70 00D0 writes the product
  to the multiplier RD, leaving R7 unchanged. When the magnitude test
  fails, RD is zero but П is **3** until the multiply replaces it.
  The emulator gives this rule priority for 0/0. For a valid negative
  quotient it truncates toward zero, then takes an arithmetic shift of
  the product. The precise last bit still needs a hardware example.
  [Table 8](s5-12/commands.pdf#page=32) gives 260 + 240 = 500 clocks
  for the two operations outside the С5-21 column. This excludes calls
  and surrounding code. Page 52's general library buffer at 0160–0170
  is beyond stock С5-12 RAM. It is unsafe to allocate it in our model.
- [Pages 44–45](s5-12/commands.pdf#page=24) describe an implicit read
  before even a plain port store. The full trace now records
  `port-pre-read` at 0856, 0858, 085B, 085F, 0863 and 088A, without
  inventing a value. These events leave the logical exchange list and
  scripted polls unchanged. The unknown control cell behind R4 is exempt.
  All six literal stores use mode 11. An actual direct read of E940
  would select input mode 10 (read and clear for a digital input).
  The tape only passes E940 to 106C, so neither the port nor that side
  effect is established. The [factory description](HARDWARE.md#direct-bus-accesses)
  remains the source for timer and connector behavior.
- [Appendix 2](s5-12/commands.pdf#page=38) confirms the seven addresses
  on both С5-11 and С5-12 and also lists them for larger machines.
  The eight-bit exception for FF78 and EF7C and the 128-word memory
  layout are more discriminating than the addresses alone.

## What might BA drive?

[Стельмашенко, 1983](ep/1983-3/31-32.md) describes a 12-bit parallel DAC,
isolated I/O and interchangeable 1K × 16 PROM modules with adapters for up
to four modules. A board search can include КР558РР11 and КР556РТ4 in
addition to the [internal ROM pairs](HARDWARE.md#where-to-look-for-the-host).
The adapters' actual address selection in PI-M is unknown.

We tried all 1024 values in each mode of overlay 2. Unscaled words
give 0000–03FF. Scaled words give 0000, 0400, …, 4000, saturating at
4000. Together these make 1040 distinct arguments to 1090. Keeping the
low 12 bits leaves only 1027, with 0000 and 4000 indistinguishable.
Any right shift loses adjacent unscaled values. Thus no fixed contiguous
12-bit slice preserves every setting. A range line, conversion in the
resident, restricted input domain or a different device remains possible.

## The 1980 book as an independent check

[Гальперин et al., selected passages](galperin/book.md) · [Original DjVu](galperin/scan.djvu)

### A conflicting operand diagram

Page 76 explicitly rules out rounding to nearest. Figure 4.3 on p. 77
places the destination in the first register field for both operations.
That disagrees with the detailed 1978 descriptions. To test the figure
literally we swapped the register fields for both operations in disposable
copies. The rest of overlay 7, including the final move from RD at 0914,
was left intact. Inputs are 0800 and 0400.

| R7 | 1978 semantics, store RD | Figure 4.3 semantics, store RD |
| --- | --- | --- |
| 2000 | 1000 | 0400 |
| 4000 | 2000 | 0400 |

In the figure's reading the division writes RC and the multiply writes
R7. RD still holds the second converted reading. Neither calculation
contributes to the stored result. In the manual's reading the divide
feeds the multiply and the multiply feeds the store. This is strong
internal evidence for the manual's register order. For an inexact
negative quotient, dropping magnitude bits and dropping low bits of
a signed expansion can still differ by one.

### Memory and firmware

- Pages 28–33 associate the С5-12 with four К535РЕ2 ROM chips and four
  К535РУ2 RAM chips. A footnote on p. 28 restricts the older С5-11's
  standard expansion to electrically rewritable PROM. If XM uses a
  standard С5-125 RAM board this favors the С5-12. Custom I/O remains
  possible on either machine.
- Table 2.4 and p. 42 distinguish a **2K** С5-125А from the **4K**
  С5-125Б. On a low-11-bit mapping the 16 result cells 0000–000F alias
  the first half of the 0800 directory. A synthetic overlay 7 call
  storing 0004 to XM[2] would replace 0880 at 0802 (film row 77).
  A 12-bit mapping keeps both values. This rules out simply dropping bit
  11 if both regions must coexist. It leaves separate spaces, relocation,
  caching the directory before reuse and bank selection open.
- Pages 90–94 put the standard С5-12 teletype dispatcher at 6000–67FE.
  None of the ten external PCs is in that range. The book also gives
  7800–7FFE for optional tests, whereas the later factory description
  places the other type 2 ROM pair at 7000–77FE. Preserve these as
  different source configurations. The modular dispatcher described
  there targets the С5-02. Pages 98–99 explicitly distinguish common,
  customer-library and application ROM content. A ROM label alone
  cannot establish the callable interface.

### Film, measurements and timing

- Figure 2.16 (pp. 38–39) shows **eight** code lines on the С5-123
  and a separate transport track. There are 379 distinct nonblank
  patterns strictly between the two full PI-M markers. No stateless
  one-byte-per-row encoding distinguishes them all. Even in rows 70–488
  alone, each of the 16 data columns has a pair of rows differing only
  in that column. A fixed eight-line selection loses data. This leaves
  multiple transfers per row, preprocessing or other reader hardware.
  The book's 25 ms step delay on p. 40 is specific to the named readers.
- Figure 2.14 and pp. 34–36 give the С5-121 channel field on ША11–14
  and module field on ША0–3 and ША6–10. Masking the literal E940 and
  A904 gives channel fields 0 and 2, but the module fields differ and
  A904 lies outside I/O. They cannot directly be two channel addresses
  on that module. A resident may translate them. The 12-bit counter
  and sign circuit do not specify the alignment of the word returned
  by 106C. The first 2048 clocks at 100 kHz take 20.48 ms alone,
  consistent with the book's 100 ms bound but incompatible with the
  [1979 notice's 10 ms](ep/1979-11-12/26-27.md) for identical timing.
- Pages 24–25 describe four К536ИК5 stages, only the last two readable,
  and explicitly allow cascading divisors. Figure 2.12 and table 2.3
  show three board channels, one with division up to 256. The book gives
  20 kHz for the chip and 10 kHz for the board. The 1983 ТО gives 7.5 kHz.
  Keep [the existing bounds](HARDWARE.md#direct-bus-accesses) tied to
  the particular board manual. None identifies the PI-M clock.
