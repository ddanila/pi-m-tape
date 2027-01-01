; PI-M: Elektronika S5 (Электроника С5) code in modern assembly language.
;
; The language is that of the "Elektronika S5 Assembly Language Handbook"
; (0.17-draft) by Leo. The names of outside addresses and the descriptions of the
; overlays are Leo's too, see ALGORITHM.md. The labels are generated.
;
; The destination comes first. R1-RF registers (hexadecimal), PC = R0.
; #N constant, @#N the cell at address N, (Rn) the cell at Rn, (Rn)+ the same, then Rn += 2.
; CALL Rn,target   jump, return address in Rn       RET Rn   PC := Rn
; JZ JL JG JGE     last result zero, negative, positive, zero or positive
; JMASK 7,target   last result not zero, overflow included
; ONE Rn           Rn := 1
; FUNC Ra,#0,Rb    Rb := Rb * Ra     FUNC Ra,#1,Rb  Rb := Rb / Ra   (signed fractions)
; .ORG gives the place in memory.bin, .PHASE the address where the code runs.
; On the right: run address, code and inferred call-site notes (resident absent).

        .CPU   S5-12
        .PCREL 2

RES_NEXT        .EQU 0x1000          ; finished, next command
RES_COMMAND     .EQU 0x1042          ; give the device with code R3 a command
RES_READ        .EQU 0x106C          ; R1 := reading from the device with code R3
RES_WAIT        .EQU 0x1072          ; probably wait for the device
RES_WRITE       .EQU 0x1090          ; write R1 to the device with code R3
RES_XM_STORE    .EQU 0x10A4          ; XM[R5] := R1
RES_XM_LOAD     .EQU 0x10B8          ; R1 := XM[R1]
RES_EXIT_STATUS .EQU 0x1276          ; finished, device status in RB
RES_EXIT_PASS   .EQU 0x127E          ; finished, no failure found
RES_EXIT_FAIL   .EQU 0x1282          ; finished, failure found
DIN3            .EQU 0xEF7C          ; ЦВХ3, mode on ХС1:Б21
TIMER_A_LOW     .EQU 0xEFE0          ; timer A low, admits clock ХС1:А19
TIMER_A_HIGH    .EQU 0xEFE2          ; timer A high, output ХС1:Б25
TIMER_B         .EQU 0xEFE4          ; timer B, ХС1:А16 to ХС1:Б24
TIMER_C         .EQU 0xEFE6          ; timer C, ХС1:Б18 to ХС1:Б22, readable
TIMER_RESET     .EQU 0xEFFE          ; access resets timer A/B/C
DOUT1           .EQU 0xFF78          ; ЦВых1, replace byte

; ==== Overlay table: load address and length in words ====

        .ORG   0x0000
        .WORD  0x0000,0x0000           ; 0
        .WORD  0x0880,0x0026           ; 1
        .WORD  0x08B0,0x0030           ; 2
        .WORD  0x0000,0x0000           ; 3
        .WORD  0x0000,0x0000           ; 4
        .WORD  0x0000,0x0000           ; 5
        .WORD  0x0000,0x0000           ; 6
        .WORD  0x08F0,0x002E           ; 7
        .WORD  0x0000,0x0000           ; 8
        .WORD  0x0920,0x0048           ; 9
        .WORD  0x0000,0x0000           ; 10
        .WORD  0x0000,0x0000           ; 11
        .WORD  0x0000,0x0000           ; 12
        .WORD  0x0970,0x0018           ; 13
        .WORD  0x0820,0x005A           ; 14
        .WORD  0x0000,0x0000           ; 15

; ==== Overlay 14, block 0820 ====
; Record results on a recorder (code BB), timed by the timer at EFE0-EFE6

        .ORG   0x0040
        .PHASE 0x0020
        ONE    RE                      ; 0020  06EA
        MOV    R8,R7                   ; 0022  8087
        AND    R8,#0x000F              ; 0024  5180 000F
        SHL    RE,R8                   ; 0028  B0E8
        CALL   RC,OV14_SUB_005E        ; 002A  C1C0 005E  ; one-hot marker, candidate card number in column 1
        MOV    R8,#0x0331              ; 002E  8180 0331  ; first five XM cells also written by setup F801 0331
        MOV    R9,#0x0015              ; 0032  8190 0015  ; 21 fixed words, candidate card columns 2-22
        CALL   RA,OV14_SUB_004A        ; 0036  C1A0 004A
        MOV    R8,R7                   ; 003A  8087
        SHR    R8,#4                   ; 003C  0484
        MOV    R9,R6                   ; 003E  8096
        SHR    R9,#8                   ; 0040  0498
        CALL   RA,OV14_SUB_004A        ; 0042  C1A0 004A  ; variable block starts at candidate column 23, count 58 would fill card
        JMP    RES_NEXT                ; 0046  8100 1000
OV14_SUB_004A:
        MOV    R1,R8                   ; 004A  8018
        CALL   R2,RES_XM_LOAD          ; 004C  C120 10B8  ; read XM[R8] for recorder
        MOV    RE,R1                   ; 0050  80E1
        CALL   RC,OV14_SUB_005E        ; 0052  C1C0 005E
        INC    R8                      ; 0056  0682
        DEC    R9                      ; 0058  0691
        JMASK  7,OV14_SUB_004A         ; 005A  F7EE
        RET    RA                      ; 005C  800A
OV14_SUB_005E:
        MOV    RD,#0x0007              ; 005E  81D0 0007
OV14_0062:
        MOV    RF,RE                   ; 0062  80FE
        CMP    RD,#0x0E00              ; 0064  31D0 0E00
        JZ     OV14_00C8               ; 0068  E85E
        CMP    RD,#0x7000              ; 006A  31D0 7000
        JZ     OV14_00BE               ; 006E  E84E
        AND    RF,RD                   ; 0070  50FD
        JMASK  7,OV14_0078             ; 0072  E704
OV14_0074:
        SHL    RD,#3                   ; 0074  03D3
        SJMP   OV14_0062               ; 0076  FFEA
OV14_0078:
        OR     RF,#0xA000              ; 0078  41F0 A000
OV14_007C:
        MOV    RB,#0x00F4              ; 007C  81B0 00F4
        MOV    R1,RF                   ; 0080  801F
        MOV    R3,#0x00BB              ; 0082  8130 00BB
        CALL   R2,RES_WRITE            ; 0086  C120 1090  ; send RF to 00BB, probable card punch, before timer setup
        MOV    (R4),R3                 ; 008A  9434
OV14_008C:
        MOV    @#TIMER_RESET,R3        ; 008C  9530 EFFE  ; reset all timer channels by access; RB=00F4 item or 00F0 pause
        MOV    @#TIMER_C,R3            ; 0090  9530 EFE6  ; program C (R3=00BB if preserved by 1090)
        ONE    R1                      ; 0094  061A
        MOV    @#TIMER_B,R1            ; 0096  9510 EFE4  ; program B with 1
        MOV    R1,RB                   ; 009A  801B
        SHR    R1,#4                   ; 009C  0414
        MOV    @#TIMER_A_HIGH,R1       ; 009E  9510 EFE2  ; load upper A stage first (F)
        AND    RB,#0x000F              ; 00A2  51B0 000F
        MOV    @#TIMER_A_LOW,RB        ; 00A6  95B0 EFE0  ; lower A stage admits input clock (4 item, 0 pause)
OV14_00AA:
        MOV    R1,@#TIMER_C            ; 00AA  8510 EFE6  ; read C counter; retry while the whole word is zero
        AND    R1,R1                   ; 00AE  5011
        JZ     OV14_00AA               ; 00B0  F8F8
        CLR    R5                      ; 00B2  0658
        MOV    (R4),R5                 ; 00B4  9454
        CMP    RD,#0x7000              ; 00B6  31D0 7000
        JZ     OV14_00D2               ; 00BA  E816
        SJMP   OV14_0074               ; 00BC  FFB6
OV14_00BE:
        MOV    RF,#0xDFFF              ; 00BE  81F0 DFFF
        MOV    RB,#0x00F0              ; 00C2  81B0 00F0
        SJMP   OV14_008C               ; 00C6  FFC4
OV14_00C8:
        AND    RF,#0x0E00              ; 00C8  51F0 0E00
        OR     RF,#0xE000              ; 00CC  41F0 E000  ; E tag ends a 12-bit group even for a blank column
        SJMP   OV14_007C               ; 00D0  FFAA
OV14_00D2:
        RET    RC                      ; 00D2  800C
        .DEPHASE

; ==== Overlay 1, block 0880 ====
; Scan up to five inputs, selected through output FF78

        .ORG   0x0100
        .PHASE 0x0020
        MOV    R9,#0x8000              ; 0020  8190 8000
OV1_0024:
        MOV    R8,R6                   ; 0024  8086
        MOV    R1,R9                   ; 0026  8019
        AND    R1,R8                   ; 0028  5018
        JZ     OV1_005C                ; 002A  E830
        NOT    R1                      ; 002C  0614
        MOV    RA,#0xB1B5              ; 002E  81A0 B1B5
        SHR    R1,#8                   ; 0032  0418
        MOV    @#DOUT1,R1              ; 0034  9510 FF78  ; ЦВых1 replace byte; one logical zero in bits 7..3
        MOV    (R4),RA                 ; 0038  94A4  ; control word B1B5, low byte B5
        NOT    R1                      ; 003A  0614
OV1_003C:
        INC    R1                      ; 003C  0612
        JMASK  7,OV1_003C              ; 003E  F7FC
        MOV    (R4),R1                 ; 0040  9414
        MOV    R3,#0xD900              ; 0042  8130 D900
        CALL   R2,RES_READ             ; 0046  C120 106C  ; read selected input D900
        SHR    RA,#8                   ; 004A  04A8
        MOV    (R4),RA                 ; 004C  94A4
        CLR    R5                      ; 004E  0658
        MOV    (R4),R5                 ; 0050  9454
        RET    PC                      ; 0052  8000  ; PC already advanced: fall through, not a subroutine return
        MOV    R5,R7                   ; 0054  8057
        CALL   R2,RES_XM_STORE         ; 0056  C120 10A4  ; save input at XM[R7]
        INC    R7                      ; 005A  0672
OV1_005C:
        SHR    R9,#1                   ; 005C  0491
        CMP    R9,#0x0400              ; 005E  3190 0400
        JZ     OV1_0066                ; 0062  E802
        SJMP   OV1_0024                ; 0064  FFBE
OV1_0066:
        JMP    RES_NEXT                ; 0066  8100 1000
        .WORD  0x0000                  ; 006A  0000
        .DEPHASE

; ==== Overlay 2, block 08B0 ====
; Output a setting, or check the status

        .ORG   0x0160
        .PHASE 0x0020
        MOV    R5,R6                   ; 0020  8056
        AND    R5,#0x0080              ; 0022  5150 0080
        JZ     OV2_0054                ; 0026  E82C
        MOV    R3,#0x8901              ; 0028  8130 8901
        CALL   R2,RES_READ             ; 002C  C120 106C  ; read 8901, retain bits 13:12 in RB
        AND    R1,#0x3000              ; 0030  5110 3000
        MOV    RB,R1                   ; 0034  80B1
        CMP    RB,#0x1000              ; 0036  31B0 1000
        JZ     OV2_004E                ; 003A  E812
        MOV    RC,#0x0800              ; 003C  81C0 0800
        MOV    R1,R7                   ; 0040  8017
        CALL   R2,RES_XM_LOAD          ; 0042  C120 10B8  ; read XM[R7] on status mismatch
        MOV    R5,R7                   ; 0046  8057
        OR     R1,RC                   ; 0048  401C
        CALL   R2,RES_XM_STORE         ; 004A  C120 10A4  ; write back with bit 11 set
OV2_004E:
        JMP    RES_EXIT_STATUS         ; 004E  8100 1276
        .WORD  0x8000                  ; 0052  8000
OV2_0054:
        MOV    R1,R7                   ; 0054  8017
        CALL   R2,RES_XM_LOAD          ; 0056  C120 10B8  ; read setting XM[R7]
        MOV    RA,R1                   ; 005A  80A1
        AND    R1,#0x03FF              ; 005C  5110 03FF
        AND    RA,#0x0800              ; 0060  51A0 0800
        JZ     OV2_0074                ; 0064  E80E
        CMP    R1,#0x0010              ; 0066  3110 0010
        JL     OV2_0072                ; 006A  E406
        MOV    R1,#0x4000              ; 006C  8110 4000
        SJMP   OV2_0074                ; 0070  EF02
OV2_0072:
        SHL    R1,#10                  ; 0072  031A
OV2_0074:
        MOV    R3,#0x00BA              ; 0074  8130 00BA
        CALL   R2,RES_WRITE            ; 0078  C120 1090  ; send setting to 00BA
        JMP    RES_NEXT                ; 007C  8100 1000
        .DEPHASE

; ==== Overlay 7, block 08F0 ====
; Two readings: ratio times r7, or difference

        .ORG   0x01E0
        .PHASE 0x0020
        MOV    RF,#0x7004              ; 0020  81F0 7004
        MOV    R9,#0x0018              ; 0024  8190 0018
OV7_0028:
        MOV    R3,#0xE940              ; 0028  8130 E940
        CALL   R2,RES_READ             ; 002C  C120 106C  ; read E940 into R1, then save in RC or RD
        MOV    (R9)+,R1                ; 0030  9119  ; byte addresses 0018, 001A alias task 0 RC, RD
        CMP    R9,#0x001C              ; 0032  3190 001C
        JZ     OV7_0046                ; 0036  E80E
        MOV    R3,#0xA904              ; 0038  8130 A904
        CALL   R2,RES_COMMAND          ; 003C  C120 1042  ; issue A904 between the two readings
        CALL   R2,RES_WAIT             ; 0040  C120 1072  ; probable wait after A904
        SJMP   OV7_0028                ; 0044  FFE2
OV7_0046:
        AND    RC,RC                   ; 0046  50CC
        JGE    OV7_004C                ; 0048  EA02
        ADD    RC,RF                   ; 004A  10CF
OV7_004C:
        AND    RD,RD                   ; 004C  50DD
        JGE    OV7_0052                ; 004E  EA02
        ADD    RD,RF                   ; 0050  10DF
OV7_0052:
        MOV    R8,R6                   ; 0052  8086
        AND    R8,#0x0010              ; 0054  5180 0010
        JMASK  7,OV7_0074              ; 0058  E71A
        FUNC   RC,#1,RD                ; 005A  0DC1 00D0  ; Q15 dividend RD, divisor RC, magnitude overflow gives RD=0 and result code 3
        FUNC   R7,#0,RD                ; 005E  0D70 00D0  ; Q15 multiplier RD receives the product, 240 clocks after 260 for division
OV7_0062:
        AND    R6,#0x0F00              ; 0062  5160 0F00  ; only the scaled value survives in RD on the ratio path, no saved division flag
        SHR    R6,#8                   ; 0066  0468
        MOV    R1,RD                   ; 0068  801D
        MOV    R5,R6                   ; 006A  8056
        CALL   R2,RES_XM_STORE         ; 006C  C120 10A4  ; store ratio or difference at XM[R5]
        JMP    RES_NEXT                ; 0070  8100 1000
OV7_0074:
        SUB    RC,RD                   ; 0074  20CD  ; first minus second cancels a shared additive offset, A904 function unknown
        MOV    RD,RC                   ; 0076  80DC
        SJMP   OV7_0062                ; 0078  FFE8
        .WORD  0x0000                  ; 007A  0000
        .DEPHASE

; ==== Overlay 9, block 0920 ====
; Samples paced by EF7C, or comparison with a limit

        .ORG   0x0240
        .PHASE 0x0020
        MOV    RD,R6                   ; 0020  80D6
        AND    RD,#0x0F00              ; 0022  51D0 0F00
        SHR    RD,#8                   ; 0026  04D8
        MOV    RB,R6                   ; 0028  80B6
        AND    RB,#0x00F0              ; 002A  51B0 00F0
        JMASK  7,OV9_0074              ; 002E  E744
OV9_0030:
        MOV    R5,@#DIN3               ; 0030  8550 EF7C  ; ЦВХ3 wait for logical 0020 clear; no read-clear command
        AND    R5,#0x0020              ; 0034  5150 0020
        JMASK  7,OV9_0030              ; 0038  F7F6
        CLR    RC                      ; 003A  06C8
        MOV    (R4),RC                 ; 003C  94C4
        MOV    R3,#0xE940              ; 003E  8130 E940
        CALL   R2,RES_READ             ; 0042  C120 106C  ; discard first E940 reading
        MOV    R3,#0xE940              ; 0046  8130 E940
        CALL   R2,RES_READ             ; 004A  C120 106C  ; keep second E940 reading
        AND    R1,R1                   ; 004E  5011
        JGE    OV9_0056                ; 0050  EA04
        ADD    R1,#0x7004              ; 0052  1110 7004
OV9_0056:
        MOV    R5,R7                   ; 0056  8057
        CALL   R2,RES_XM_STORE         ; 0058  C120 10A4  ; save converted sample at XM[R7]
        INC    R7                      ; 005C  0672
        DEC    RD                      ; 005E  06D1
        JZ     OV9_0070                ; 0060  E80E  ; last sample skips re-arm
OV9_0062:
        MOV    R5,@#DIN3               ; 0062  8550 EF7C  ; ЦВХ3 wait for logical 0020 set; other bits ignored
        AND    R5,#0x0020              ; 0066  5150 0020
        JZ     OV9_0062                ; 006A  F8F6
        MOV    (R4),RC                 ; 006C  94C4
        SJMP   OV9_0030                ; 006E  FFC0
OV9_0070:
        JMP    RES_NEXT                ; 0070  8100 1000
OV9_0074:
        SHR    RB,#4                   ; 0074  04B4
        MOV    R1,RB                   ; 0076  801B
        CALL   R2,RES_XM_LOAD          ; 0078  C120 10B8  ; read XM[m] for comparison
        MOV    R8,R1                   ; 007C  8081
        MOV    R1,RD                   ; 007E  801D
        CALL   R2,RES_XM_LOAD          ; 0080  C120 10B8  ; read XM[n] for comparison
        SUB    R8,R1                   ; 0084  2081
        JGE    OV9_008A                ; 0086  EA02  ; overflow falls through to negate the wrapped difference
        NEG    R8                      ; 0088  0686
OV9_008A:
        MOV    R1,R7                   ; 008A  8017
        AND    R1,#0xF000              ; 008C  5110 F000
        SHR    R1,#12                  ; 0090  041C
        AND    R7,#0x0FFF              ; 0092  5170 0FFF
        CALL   R2,RES_XM_LOAD          ; 0096  C120 10B8  ; read limit selected by original R7 high nibble
        SUB    R8,R1                   ; 009A  2081
        JG     OV9_00A4                ; 009C  E206  ; only positive selects 2000, equality at either limit and overflow give 1000
        MOV    R1,#0x1000              ; 009E  8110 1000
        SJMP   OV9_00A8                ; 00A2  EF04
OV9_00A4:
        MOV    R1,#0x2000              ; 00A4  8110 2000
OV9_00A8:
        MOV    R5,R7                   ; 00A8  8057
        CALL   R2,RES_XM_STORE         ; 00AA  C120 10A4  ; store verdict 1000 or 2000 at XM[R7] (masked), both blank on BB
        SJMP   OV9_0070                ; 00AE  FFC0
        .DEPHASE

; ==== Overlay 13, block 0970 ====
; Look for a "bad" mark (2000)

        .ORG   0x02E0
        .PHASE 0x0020
        MOV    RA,R6                   ; 0020  80A6
        AND    RA,#0x0FF0              ; 0022  51A0 0FF0
        SHR    RA,#4                   ; 0026  04A4
        MOV    R9,R7                   ; 0028  8097
        AND    R9,#0xF000              ; 002A  5190 F000
        SHR    R9,#12                  ; 002E  049C  ; retouched row 472: extract count from high nibble
        AND    R7,#0x0FFF              ; 0030  5170 0FFF
        MOV    R8,R7                   ; 0034  8087  ; R8 keeps the low 12 bits of the caller parameter on both exits
OV13_0036:
        MOV    R1,RA                   ; 0036  801A
        CALL   R2,RES_XM_LOAD          ; 0038  C120 10B8  ; check XM[RA] for 2000, stop at first match
        INC    RA                      ; 003C  06A2  ; advance before the test, so RA-1 identifies a matching cell
        CMP    R1,#0x2000              ; 003E  3110 2000
        JZ     OV13_004C               ; 0042  E808
        DEC    R9                      ; 0044  0691  ; initial zero count wraps to FFFF after first non-match
        JMASK  7,OV13_0036             ; 0046  F7EE
        JMP    RES_EXIT_PASS           ; 0048  8100 127E  ; window exhausted with R9=0, no automatic recorder call
OV13_004C:
        JMP    RES_EXIT_FAIL           ; 004C  8100 1282  ; first failure, R9 still includes this cell, R9-1 remain
        .DEPHASE
        .END
