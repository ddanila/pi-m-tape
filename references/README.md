# Sources for the PI-M reconstruction

[Hardware findings and measurements](HARDWARE.md) · [Earlier МПСС editions](mpss/README.md) · [Overlay experiments](mpss/RECONSTRUCTION.md)

## Электроника С5-12

[Russian reading edition](s5-12/manual.md) · [Complete factory scans](s5-12/scans.djvu) · [Source DjVu](https://dekatronpc.com/images/1/1c/C5-12.djvu)

The same 27-frame file contains **3.035.315 ИЭ** (operating instructions,
frames 1–8) and **3.035.315 ТО** (technical description, frames 9–27).
Both colophons say 02.83. The last two frames are the right and left portions
of ТО figure 1. Cite the document code with the printed page, since pagination
restarts. The ИЭ and ТО contact tables and electrical specifications differ
in places. The edition retains both. These are historical sources.

## Электронная промышленность

The two PDFs keep complete original pages in printed order, including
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

## Editorial scope and verification

The Markdown editions use modernized punctuation, paragraph breaks and
technical notation. They remove line-break hyphenation, correct recognition
errors and apparent misprints, and normalize repeated bibliographic entries.
Tables are reflowed, sometimes transposed. Diagrams and photographs remain
in the scans. Check the original for graphical labels, faint marks and
handwritten changes. In particular see the model correction on p. 26, the
dimensional example on p. 49 and the equipment matrix on p. 50 of 1979.
The journal uses both generic and version-specific model names.

Two Russian OCR models and separate column readings were used for review,
with visual checks of the scans, including numerical data and disputed
passages. The editions are reading texts, not certified diplomatic copies.
Each journal issue has two unnumbered PDF pages before printed page 1.
All 39 selected pages matched the source renderings at 300 dpi.

Run `python3 references/check_sources.py` from the repository root.
Optional arguments are the two original full issues, 1978 then 1979.
With these it also compares every page using Poppler's `pdftoppm`.
Neither the full issues nor intermediate recognition files are required
for the normal check.

Original publications, figures and their transcriptions retain their
respective rights. The repository license covers project code and analysis.
