# PI-M on the С5-12

The [factory instructions and technical description](s5-12/manual.md) give
a concrete machine on which to test Leo's interpretation. **All seven
direct I/O addresses match.** Six overlays use only ten distinct external
control-transfer targets. All ten fit in the **first pair of ROM chips**.
Neither observation identifies a particular installation.

[The УСК-6 equipment descriptions](USK6.md) independently favor С5-12.
They also suggest a card punch for BB and identify ФСМ as the
program input device on [p. 178](usk6/173-179.pdf#page=6). Port numbers, signal polarity and timing still need separate
evidence.

Hex numbers below are CPU byte addresses unless marked XM (word index).
Run `python3 check_s5.py` from the repository root to regenerate the ROM
indices and the conflicting film rows, check all nine direct port sites
and exercise the polling loops with independent inputs.

## Where to look for the host

ТО §§3.8, 5.5–5.11, 6.2 and 7.2–7.7, tables 5, 6 and 8, and ИЭ §5.4
distinguish two strap configurations. The chip address comes from ША5–14,
or the low ten bits of the CPU **word** address. DS1 and DS2 supply the
two halves of each word (manual bits 0–7 and 8–15). DS3 and DS4 supply
the other 1024 words.

| Configuration | DS1 + DS2 | DS3 + DS4 | Typical start |
| --- | --- | --- | --- |
| Type 1 | 1000–17FE | 1800–1FFE | 1000 |
| Type 2 | 7000–77FE | 6000–67FE | 6000 |

The start selection is separate from the ROM straps. In the documented
debug setup, zone 1 RAM replaces internal RAM, the user program runs at
1000–1FFE, and the teletype dispatcher ТВДС occupies 6000–67FE. Thus the
literal addresses on the film fit an application resident in normal ROM
**or** its test image in RAM. The same DS1/DS2 chip indices appear at
7000–77FE after restrapping. This does not relocate the operands on tape.

| Byte PC | Index in each DS1/DS2 chip | Inferred use |
| --- | --- | --- |
| 1000 | 000 | Start candidate and common exit |
| 1042 | 021 | Command |
| 106C | 036 | Read |
| 1072 | 039 | Possible wait |
| 1090 | 048 | Write |
| 10A4 | 052 | XM store |
| 10B8 | 05C | XM fetch |
| 1276 | 13B | Status exit |
| 127E | 13F | Pass |
| 1282 | 141 | Fail |

For a candidate ROM, inspect each paired byte at these indices and follow
the branches. The six subroutine entries must be compatible with a link in
R2. The exits have no such obligation. Other chips may still contain their
implementations. Look for an assembly or ROM order sheet specifying system,
board and chip position, the identification scheme described by
[Маслеников, p. 113](ep/1979-11-12/108-114.md). ТО §7.1 identifies the ROM
documentation procedure as 0.303.009 Д and the dispatcher description
and user guide as 0.303.008 Д1 and Д2.

The [1980 book](galperin/book.md) describes the same dispatcher address
but a different optional test area. See the [comparison](COMMANDS.md#memory-and-firmware)
for the ROM part numbers, task layout and 2K RAM alternative.

## A constraint on XM

The [family comparison](ep/1979-11-12/09-12.md), table 1, gives both
С5-11 and С5-12 128 words of RAM, four parallel bytes and three timer
channels. The С5-12 doubles the 1024-word ROM. The highest entry, 1282,
fits even the smaller capacity if based at 1000. The largest overlay ends
at 00D2 inclusive, leaving 22 words after it. The [placement
test](mpss/RECONSTRUCTION.md#where-the-overlays-run) still applies.

The [С5-125 specification](ep/1979-11-12/26-27.md) gives 4096 × 16 bits.
That capacity matches a 12-bit index. Test the simplest translation
`CPU = base + 2 × XM` for one static 4K expansion in the type 1 layout.

| Zone | Base | XM 0331 | XM 0800–0987 span | Conflict with type 1 |
| --- | --- | --- | --- | --- |
| 1 | 0000 | 0662 | 1000–130E | All 350 words, all ten entry PCs |
| 2 | 2000 | 2662 | 3000–330E | None |
| 3 | 4000 | 4662 | 5000–530E | None |
| 4 | 6000 | 6662 | 7000–730E | None |

For instance, row 75 would put 0000 at 1000, and row 177 would put
EFE4 at 10B8. The manual requires disabling overlapping internal memory
with Бл ЗУД. A single always-visible zone 1 cannot expose both images.
In the type 2 debug setup the same alias would overwrite application RAM,
and zone 4 overlaps both ROM ranges. Bank switching, address translation
and a device accessed through a resident protocol remain possible.
The 12-bit width is explicit for some fields only. Other routines pass
the unmasked R7 or increment an address, so the emulator retains those bits.
The [П5-ППЗУ](ep/1979-11-12/51.md) has only 1024 words and is described
as a ROM substitute. A single such module cannot hold the full flat XM space.

## Direct bus accesses

ТО fig. 2 and §§6.3–6.4 number address lines from the high end. The
top three bits select I/O. ША4 and ША5 are CPU address bits 11 and 10
in our LSB-first notation. Table 9 gives replace, AND, OR, replace for
00, 01, 10, 11 respectively on digital writes. All the literal addresses
below have 11. The timer has its own register semantics.

| XM instruction | Port | Operation and evidence |
| --- | --- | --- |
| 088A | FF78 | Replace ЦВых1 with one logical zero in an otherwise set byte |
| 0928, 0941 | EF7C | Poll ЦВХ3 masked by 0020, first clear, then set between samples |
| 0856 | EFFE | Access resets all timer channels |
| 0858, 0865 | EFE6 | Set C, then read its counter until the word is nonzero |
| 085B | EFE4 | Set B to 1 |
| 085F, 0863 | EFE2, EFE0 | Program A high then low, opening the input clock on the second write |

**Electrical interpretation.** ИЭ tables 1–3 and ТО tables 1–3 agree on
the relevant connector rows. The digital signals use inverse logic. In
level mode a clear 0020 means a high physical level on the selected input.
ЦВХ3 mode is selected on ХС1:Б21. The pulse mode stores an input. EF7C
does not request the 10 read-and-clear operation. Repeated alternation
therefore favors level mode unless another mechanism clears the latch.
The tests also show that stuck logical high prevents any pair of samples,
while stuck low permits the first pair and blocks re-arming for the next.

| Logical value or mask | If connector row 0 is MSB | If row 0 is LSB |
| --- | --- | --- |
| FF78 = 7F | ХС2:А18 | ХС2:А9 |
| BF | ХС2:А17 | ХС2:Б11 |
| DF | ХС2:Б18 | ХС2:А12 |
| EF | ХС2:А14 | ХС2:Б15 |
| F7 | ХС2:Б15 | ХС2:А14 |
| EF7C & 20 | ХС1:Б28 | ХС1:Б23 |

The first column of contacts follows the manual's bus convention. The
connector tables index a local byte 0–7 without spelling out its numeric
weight. Keep both mappings until a schematic or measurement resolves it.
The setup pair F801 0331 exercises the five outputs in the order shown.
Only one bit changes polarity relative to FF in each selection.

**Timing.** In the present 1090 stand-in R3 remains 00BB. The code writes
that register to [R4], reset and C without reloading it. Preservation by
the actual resident remains a prediction. B and C are readable. The C
loop tests the whole returned word, including non-unit values. It does
not measure elapsed time or isolate a ready flag.

ТО §§3.14 and 6.3.8–9 describe two common modes selected by external
jumpers. As a divider, A multiplies two factors in 1–16. Interpreting F
as 15 and 0 as 16 gives Leo's 60 and 240 **input periods per A output**
for F4 and F0. At the specified 7.5 kHz maximum external input, those
would be at least 8 and 32 ms. There is no proof of the clock, wiring
from A to C, or the count encoding of zero. The modulator instead
adjusts each higher hex digit by one without carry. The description
calls each stage four bits but specifies ШИ11–15 for the setting. Keep
the full C write rather than silently truncating BB to B.

A input/output is ХС1:А19/Б25, B is А16/Б24 and C is Б18/Б22.
ТО §6.4.3 gives seven clocks to write and eight to read from the initiating
microstore request. These are bus timings. They exclude other instruction
work, and a missing device can time out without halting the processor.
The test streams count logical polls only.

## What the journal adds

- The [1978 overview](ep/1978-5/30-32.md) separates byte-channel programs
  from device drivers. The [interface paper](ep/1978-5/33-34.md) and its
  [1979 successor](ep/1979-11-12/103-105.md) document controller registers
  and distinguish first-generation hardware from С5-21. D900, 8901, A904,
  BA and BB fall outside E000–FFFF. E940 passes the range test but is
  loaded as a parameter to 106C. No overlay directly dereferences it.
  The emulator's FF00 for R4 is a placeholder.
- [1978 software](ep/1978-5/35-36.md) describes checking a punched copy
  against printed output and transferring it to a БЭСМ-6 for ROM preparation.
  The [cross-tools paper](ep/1978-5/37-38.md) describes binding modules
  at specified addresses. Neither supplies our film reader or record format.
  С5-123 supports conventional punches and readers. A paper-tape transfer
  path alone does not explain the PI-M film.
- [1979 software, pp. 111–112](ep/1979-11-12/108-114.md) describes НАЧАТЬ,
  ВЫЗОВ, ВЫХОД, ОБМЕН and ЖДАТЬ. Those macro names provide no numeric
  entry table. In particular 1072 remains a possible wait. A debug panel
  can also reassign digital channels to interrupts (ТО fig. 4). Do not
  import that wiring into normal execution.
- The [dialogue debugger](ep/1979-11-12/114-116.md),
  [ЕС simulation](ep/1979-11-12/116-117.md) and
  [combined modeling](ep/1979-11-12/118-119.md) motivate supplying input
  streams separately from instructions. The new tests change poll values
  and length, leaving the resident stubs alone. The [С5-11 bench](ep/1979-11-12/119-121.md)
  suggests checking RAM at stops and separating extra RAM from ROM emulation.
- The [spectrophotometers](ep/1979-11-12/46-48.md),
  [length measurement bench](ep/1979-11-12/48-49.md) and
  [instrument comparison](ep/1979-11-12/49-50.md) supply parallels for
  sampling, tolerance checks, extra memory and output devices. They do
  not identify PI-M. The [BASIC article](ep/1978-5/38-39.md) concerns
  С5-01 and gives no reason to classify the step stream as BASIC.
