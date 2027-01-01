# Sources for the PI-M reconstruction

[Hardware findings and measurements](HARDWARE.md) · [Earlier МПСС editions](mpss/README.md) · [Overlay experiments](mpss/RECONSTRUCTION.md)

## Р1-М and УСК-6

[Identification and card reconstruction](USK6.md) · [Decoder](../card.py)

- Ипполитов, Кучевский, Юдин, *Методы и средства объективного контроля*
  (Воронеж, 2011), §5.2.2. [Russian selection](usk6/mk.md) ·
  [Original pages 173–179](usk6/173-179.pdf) · [University PDF](https://fs.guap.ru/uvc/meth/5_3.pdf).
  The seven page images match at 300 dpi. Full source SHA-256
  `71d7139fb79d5368ae80b87ac2e4e1531ee31a619313961fcb5266738fcad0ae`.
- *Бортовой комплекс самолётовождения, прицеливания и управления вооружением
  самолёта МиГ-29Б*, §8.3. [Russian selection and card table](usk6/card.md) ·
  [Online edition](https://djvu.online/file/CunFc0asWr5Zm).
  Original WebP pages [392](usk6/392.webp), [393](usk6/393.webp),
  [394](usk6/394.webp), [395](usk6/395.webp), [396](usk6/396.webp) and
  [397](usk6/397.webp) correspond to viewer images 393–398. The [card layout page](https://djvu.online/jpg1/C/u/n/CunFc0asWr5Zm/395.webp)
  is the basis for the column numbers.
- [Production history, modernization and metrology](usk6/history.md).
  The [2017 audit](usk6/audit.pdf) preserves the title and p. 66.
  Full source SHA-256
  `90ec2eab7ac26abb818e29db31fcb9fa5082aed21f303bab76c8775813974d66`.
  The factory history is a web article. The Ukrinmash catalogue entry
  is checked against the public text only.

The Russian selections distinguish original wording from summaries.
The scans keep neighboring material and diagrams. To compare the textbook
and audit selections with the complete originals, run
`python3 references/check_sources.py --guap 5_3.pdf --audit audit-full.pdf`
with paths to the full downloads. See the [operating sequence and arithmetic
checks](USK6.md#operating-sequence).

## Электроника С5-12

[Russian reading edition](s5-12/manual.md) · [Complete factory scans](s5-12/scans.djvu) · [Source DjVu](https://dekatronpc.com/images/1/1c/C5-12.djvu)

The same 27-frame file contains **3.035.315 ИЭ** (operating instructions,
frames 1–8) and **3.035.315 ТО** (technical description, frames 9–27).
Both colophons say 02.83. The last two frames are the right and left portions
of ТО figure 1. Cite the document code with the printed page, since pagination
restarts. The ИЭ and ТО contact tables and electrical specifications differ
in places. The edition retains both. These are historical sources.

## Система команд, 1978

[Russian technical reading edition](s5-12/commands.md) · [Museum scan](s5-12/commands.pdf) · [Retro-Computer.ru, record 986](https://retro-computer.ru/Lists/DocumentList/DispForm.aspx?ID=986)

The cover identifies the С5-12. Inside, the book covers several С5 models.
The title reads 0.30.008 Д, while the document series on pp. 7–9 uses
0.303.008. The edition follows the sections in order, condensing the prose
and normalizing formulas and tables. It is an abridged reference. Consult
the scan for full text, figures, other worked examples and handwriting.
The original file has 40 frames ending on printed p. 76. The contents
advertise more tables than the scan supplies. See the [PI-M checks](COMMANDS.md)
for testable consequences and discrepancies with other manuals.

## Электронная промышленность

The four journal PDFs keep complete original pages in printed order, including
neighboring material. Each article links to its first scan. Shared pages
appear just once. The selection covers the family, interfaces, software,
program debugging, memory and comparable instruments. The 1978 language
article and the 1979 memory notice are included for context.

### 1978 № 5

[Scans, pp. 30–39](ep/1978-5/scans.pdf) · [Full issue](https://oldpc.su/lib/magaz/elecprom/1978-05.pdf)

- 30–32 · [Универсальные управляющие микро-ЭВМ «Электроника С5»](ep/1978-5/30-32.md)
- 33–34 · [Принципы организации интерфейса микро-ЭВМ семейства «Электроника С5»](ep/1978-5/33-34.md)
- 35–36 · [Принципы создания программного обеспечения микро-ЭВМ семейства «Электроника С5»](ep/1978-5/35-36.md)
- 37–38 · [Кросс-средства разработки и отладки программ для микро-ЭВМ](ep/1978-5/37-38.md)
- 38–39 · [Структура языка программирования для микро-ЭВМ «Электроника С5-01»](ep/1978-5/38-39.md)

### 1979 № 11–12

[Scans, pp. 9–12, 26–27, 46–51, 103–105, 108–121](ep/1979-11-12/scans.pdf) · [Full issue](https://oldpc.su/lib/magaz/elecprom/1979-11_12.pdf)

- 9–12 · [Развитие микро-ЭВМ семейства «Электроника С5» и систем на их основе](ep/1979-11-12/09-12.md)
- 26–27 · [Набор функциональных модулей для одноплатной микро-ЭВМ «Электроника С5-12»](ep/1979-11-12/26-27.md)
- 46–48 · [Спектрофотометры, управляемые от микро-ЭВМ](ep/1979-11-12/46-48.md)
- 48–49 · [Комплекс отладки рабочих программ микро-ЭВМ «Электроника С5-12» для длинномеров ИЗГ-4 и ИЗВ-4](ep/1979-11-12/48-49.md)
- 49–50 · [Микро-ЭВМ «Электроника С5-12» в оптико-механических приборах](ep/1979-11-12/49-50.md)
- 51 · [«Электроника П5-ППЗУ»](ep/1979-11-12/51.md)
- 103–105 · [Принципы построения микроэлектронных устройств сопряжения для микро-ЭВМ «Электроника С5»](ep/1979-11-12/103-105.md)
- 108–114 · [Развитие программного обеспечения микро-ЭВМ «Электроника С5»](ep/1979-11-12/108-114.md)
- 114–116 · [Система диалоговой отладки программ микро-ЭВМ «Электроника С5» на универсальной ЭВМ](ep/1979-11-12/114-116.md)
- 116–117 · [Автоматизированные средства отладки целевых программ микро-ЭВМ «Электроника С5» на базе ЕС ЭВМ](ep/1979-11-12/116-117.md)
- 118–119 · [Отладка алгоритмов и программ для систем управления электротермическим оборудованием](ep/1979-11-12/118-119.md)
- 119–121 · [Средства отладки программ на базе микро-ЭВМ «Электроника С5-11»](ep/1979-11-12/119-121.md)

### 1979 № 6

[Scans, pp. 29–33](ep/1979-6/scans.pdf) · [Full issue](https://oldpc.su/lib/magaz/elecprom/1979-06.pdf)

- 29–33 · [Редакционно-отладочный комплекс для микро-ЭВМ семейства «Электроника С5»](ep/1979-6/29-33.md)

### 1983 № 3

[Scans, pp. 31–32, 53–54](ep/1983-3/scans.pdf) · [Full issue](https://oldpc.su/lib/magaz/elecprom/1983-03.pdf)

- 31–32 · [Функциональные модули для построения вычислительных комплексов на базе микроЭВМ «Электроника С5»](ep/1983-3/31-32.md)
- 53–54 · [Отладочный комплекс на основе ВУМС «Электроника Д3-28»](ep/1983-3/53-54.md)

## Микро-ЭВМ «Электроника С5» и их применение, 1980

М. П. Гальперин, В. Я. Кузнецов, Ю. А. Маслеников, В. Е. Панкин,
В. П. Цветов, А. И. Боровской. *Микро-ЭВМ «Электроника С5» и их применение*.
Под ред. В. М. Пролейко. М., Советское радио, 1980. 160 с.
[Original DjVu](galperin/scan.djvu) · [Edited technical selections](galperin/book.md) · [Source archive](http://publ.lib.ru/ARCHIVES/G/GAL%27PERIN_Mark_Petrovich/_Gal%27perin_M.P..html#0001) · [Catalog](https://sci.ru/disk/file/21208)

The archive's Elect-C5.djv is preserved unchanged. The file has 159
frames, including the contents on p. 157 and the colophon on p. 158.
The 160-page count is bibliographic. The reading text covers selected
material relevant to the reconstruction. See [the operand conflict
and hardware checks](COMMANDS.md#the-1980-book-as-an-independent-check).

## Editorial scope and verification

The Markdown editions use modernized punctuation, paragraph breaks and
technical notation. They remove line-break hyphenation, correct recognition
errors and apparent misprints, and normalize repeated bibliographic entries.
Tables are reflowed, sometimes transposed. Diagrams and photographs remain
in the scans. Check the original for graphical labels, faint marks and
handwritten changes. In particular see the model correction on p. 26, the
dimensional example on p. 49 and the equipment matrix on p. 50 of 1979.
The journal uses both generic and version-specific model names.

The initial 39 journal pages used two Russian OCR models and separate
column readings. For the nine additional pages, column OCR was checked
against the source text layer and page images, including the diagrams
on pp. 53–54. The 1978 command book's text layer is particularly noisy.
Its reading edition uses the page images. Only original scans and final
texts are kept here.

Run `python3 references/check_sources.py` from the repository root.
Optionally pass the full issues in order 1978 № 5, 1979 № 11–12,
1979 № 6, 1983 № 3. The first two alone are also supported. The check
compares selected pages with their sources using Poppler at 300 dpi.
The first three issues have a two-page offset and the 1983 issue has
a three-page offset for the selected pages.

Original publications, figures and their transcriptions retain their
respective rights. The repository license covers project code and analysis.

## Program readers and measurement algorithms

[Experiments and implications for PI-M](READER.md) · [SHA-256 inventory](reader.sha256)

The four Soviet inventor's certificates are complete publisher scans as
served by Google Patents. The Russian texts are condensed technical reading
editions checked against the descriptions and drawings. They retain component
numbers and page links, omitting legal boilerplate and repeated claim language.
Only the last title page explicitly names the Rostov bureau in this set.

| Certificate | Reading edition | Original PDF | Download |
|---|---|---|---|
| SU 1119030 | [Addressed rows and confidence](rostov/1119030.md) | [5 pages](rostov/SU1119030A1.pdf) | [Source](https://patentimages.storage.googleapis.com/63/2d/72/72b9e92bcb50ee/SU1119030A1.pdf) |
| SU 1132280 | [Timed observation](rostov/1132280.md) | [7 pages](rostov/SU1132280A1.pdf) | [Source](https://patentimages.storage.googleapis.com/8d/da/12/5e5a2b594294bc/SU1132280A1.pdf) |
| SU 1275472 | [Reference correction](rostov/1275472.md) | [8 pages](rostov/SU1275472A1.pdf) | [Source](https://patentimages.storage.googleapis.com/6c/81/18/3f2c40e319c04d/SU1275472A1.pdf) |
| SU 1656557 | [Address modification](rostov/1656557.md) | [12 pages](rostov/SU1656557A1.pdf) | [Source](https://patentimages.storage.googleapis.com/e6/9e/27/8151bbfa6b0c01/SU1656557A1.pdf) |

Румянцев, Акиндеев, Константинов и др., [Инженерно-авиационная служба и
эксплуатация авиационного оборудования](https://ru.djvu.online/file/sJH4lYSbEbk3Y)
(1970). [Russian technical selection and all 22 page links](rum1970/control.md),
printed pp. 242–263. The WebP images are unchanged viewer scans, named by
printed page. Add one for the image number in the [viewer image URL](https://djvu.online/jpg1/s/J/H/sJH4lYSbEbk3Y/262.webp).
Figure 10.32 is transcribed hole by hole, including the exceptional use of
the parity position in row 13.
