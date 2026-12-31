; PI-M: Elektronika S5 (Электроника С5) code in modern-style assembly.
; The notation is this project's own; destination comes first.
;
; r1-r15 registers (decimal), pc = register 0. #N constant, [N] memory or device,
; [r4] memory at r4, [r9++] the same, then r9 += 2.
; CALL target, rN   jump, return address in rN      RET rN   pc = rN
; BEQ BNE BMI BGT BGE   last result zero, not zero, negative, positive, zero or positive
; TST r   set flags from r (AND r, r)               SET1 r   r = 1    NEG r   r = -r
; MULF, DIVF   signed fractions                     NOP      8000, pc = pc
; ext_NNNN is an address not on the tape. On the right: run address and code.
; Block descriptions are based on the work of Leo, see ALGORITHM.md.

; ==== Block 0820, table entry 14 ====
; Record results on a recorder (code BB), timed by the timer at EFE0-EFE6

        SET1   r14                    ; 0020  06EA
        MOV    r8, r7                 ; 0022  8087
        AND    r8, #0x000F            ; 0024  5180 000F
        SHL    r14, r8                ; 0028  B0E8
        CALL   sub_005E, r12          ; 002A  C1C0 005E
        MOV    r8, #0x0331            ; 002E  8180 0331
        MOV    r9, #0x0015            ; 0032  8190 0015
        CALL   sub_004A, r10          ; 0036  C1A0 004A
        MOV    r8, r7                 ; 003A  8087
        SHR    r8, #4                 ; 003C  0484
        MOV    r9, r6                 ; 003E  8096
        SHR    r9, #8                 ; 0040  0498
        CALL   sub_004A, r10          ; 0042  C1A0 004A
        JMP    ext_1000               ; 0046  8100 1000
sub_004A:
        MOV    r1, r8                 ; 004A  8018
        CALL   ext_10B8, r2           ; 004C  C120 10B8
        MOV    r14, r1                ; 0050  80E1
        CALL   sub_005E, r12          ; 0052  C1C0 005E
        INC    r8                     ; 0056  0682
        DEC    r9                     ; 0058  0691
        BNE    sub_004A               ; 005A  F7EE
        RET    r10                    ; 005C  800A
sub_005E:
        MOV    r13, #0x0007           ; 005E  81D0 0007
L_0062:
        MOV    r15, r14               ; 0062  80FE
        CMP    r13, #0x0E00           ; 0064  31D0 0E00
        BEQ    L_00C8                 ; 0068  E85E
        CMP    r13, #0x7000           ; 006A  31D0 7000
        BEQ    L_00BE                 ; 006E  E84E
        AND    r15, r13               ; 0070  50FD
        BNE    L_0078                 ; 0072  E704
L_0074:
        SHL    r13, #3                ; 0074  03D3
        BRA    L_0062                 ; 0076  FFEA
L_0078:
        OR     r15, #0xA000           ; 0078  41F0 A000
L_007C:
        MOV    r11, #0x00F4           ; 007C  81B0 00F4
        MOV    r1, r15                ; 0080  801F
        MOV    r3, #0x00BB            ; 0082  8130 00BB
        CALL   ext_1090, r2           ; 0086  C120 1090
        ST     [r4], r3               ; 008A  9434
L_008C:
        ST     [0xEFFE], r3           ; 008C  9530 EFFE
        ST     [0xEFE6], r3           ; 0090  9530 EFE6
        SET1   r1                     ; 0094  061A
        ST     [0xEFE4], r1           ; 0096  9510 EFE4
        MOV    r1, r11                ; 009A  801B
        SHR    r1, #4                 ; 009C  0414
        ST     [0xEFE2], r1           ; 009E  9510 EFE2
        AND    r11, #0x000F           ; 00A2  51B0 000F
        ST     [0xEFE0], r11          ; 00A6  95B0 EFE0
L_00AA:
        LD     r1, [0xEFE6]           ; 00AA  8510 EFE6
        TST    r1                     ; 00AE  5011
        BEQ    L_00AA                 ; 00B0  F8F8
        CLR    r5                     ; 00B2  0658
        ST     [r4], r5               ; 00B4  9454
        CMP    r13, #0x7000           ; 00B6  31D0 7000
        BEQ    L_00D2                 ; 00BA  E816
        BRA    L_0074                 ; 00BC  FFB6
L_00BE:
        MOV    r15, #0xDFFF           ; 00BE  81F0 DFFF
        MOV    r11, #0x00F0           ; 00C2  81B0 00F0
        BRA    L_008C                 ; 00C6  FFC4
L_00C8:
        AND    r15, #0x0E00           ; 00C8  51F0 0E00
        OR     r15, #0xE000           ; 00CC  41F0 E000
        BRA    L_007C                 ; 00D0  FFAA
L_00D2:
        RET    r12                    ; 00D2  800C

; ==== Block 0880, table entry 1 ====
; Scan up to five inputs, selected through output FF78

        MOV    r9, #0x8000            ; 0020  8190 8000
L_0024:
        MOV    r8, r6                 ; 0024  8086
        MOV    r1, r9                 ; 0026  8019
        AND    r1, r8                 ; 0028  5018
        BEQ    L_005C                 ; 002A  E830
        NOT    r1                     ; 002C  0614
        MOV    r10, #0xB1B5           ; 002E  81A0 B1B5
        SHR    r1, #8                 ; 0032  0418
        ST     [0xFF78], r1           ; 0034  9510 FF78
        ST     [r4], r10              ; 0038  94A4
        NOT    r1                     ; 003A  0614
L_003C:
        INC    r1                     ; 003C  0612
        BNE    L_003C                 ; 003E  F7FC
        ST     [r4], r1               ; 0040  9414
        MOV    r3, #0xD900            ; 0042  8130 D900
        CALL   ext_106C, r2           ; 0046  C120 106C
        SHR    r10, #8                ; 004A  04A8
        ST     [r4], r10              ; 004C  94A4
        CLR    r5                     ; 004E  0658
        ST     [r4], r5               ; 0050  9454
        NOP                           ; 0052  8000
        MOV    r5, r7                 ; 0054  8057
        CALL   ext_10A4, r2           ; 0056  C120 10A4
        INC    r7                     ; 005A  0672
L_005C:
        SHR    r9, #1                 ; 005C  0491
        CMP    r9, #0x0400            ; 005E  3190 0400
        BEQ    L_0066                 ; 0062  E802
        BRA    L_0024                 ; 0064  FFBE
L_0066:
        JMP    ext_1000               ; 0066  8100 1000
        .word  0x0000                 ; 006A  0000

; ==== Block 08B0, table entry 2 ====
; Output a setting, or check the status

        MOV    r5, r6                 ; 0020  8056
        AND    r5, #0x0080            ; 0022  5150 0080
        BEQ    L_0054                 ; 0026  E82C
        MOV    r3, #0x8901            ; 0028  8130 8901
        CALL   ext_106C, r2           ; 002C  C120 106C
        AND    r1, #0x3000            ; 0030  5110 3000
        MOV    r11, r1                ; 0034  80B1
        CMP    r11, #0x1000           ; 0036  31B0 1000
        BEQ    L_004E                 ; 003A  E812
        MOV    r12, #0x0800           ; 003C  81C0 0800
        MOV    r1, r7                 ; 0040  8017
        CALL   ext_10B8, r2           ; 0042  C120 10B8
        MOV    r5, r7                 ; 0046  8057
        OR     r1, r12                ; 0048  401C
        CALL   ext_10A4, r2           ; 004A  C120 10A4
L_004E:
        JMP    ext_1276               ; 004E  8100 1276
        NOP                           ; 0052  8000
L_0054:
        MOV    r1, r7                 ; 0054  8017
        CALL   ext_10B8, r2           ; 0056  C120 10B8
        MOV    r10, r1                ; 005A  80A1
        AND    r1, #0x03FF            ; 005C  5110 03FF
        AND    r10, #0x0800           ; 0060  51A0 0800
        BEQ    L_0074                 ; 0064  E80E
        CMP    r1, #0x0010            ; 0066  3110 0010
        BMI    L_0072                 ; 006A  E406
        MOV    r1, #0x4000            ; 006C  8110 4000
        BRA    L_0074                 ; 0070  EF02
L_0072:
        SHL    r1, #10                ; 0072  031A
L_0074:
        MOV    r3, #0x00BA            ; 0074  8130 00BA
        CALL   ext_1090, r2           ; 0078  C120 1090
        JMP    ext_1000               ; 007C  8100 1000

; ==== Block 08F0, table entry 7 ====
; Two readings: ratio times r7, or difference

        MOV    r15, #0x7004           ; 0020  81F0 7004
        MOV    r9, #0x0018            ; 0024  8190 0018
L_0028:
        MOV    r3, #0xE940            ; 0028  8130 E940
        CALL   ext_106C, r2           ; 002C  C120 106C
        ST     [r9++], r1             ; 0030  9119
        CMP    r9, #0x001C            ; 0032  3190 001C
        BEQ    L_0046                 ; 0036  E80E
        MOV    r3, #0xA904            ; 0038  8130 A904
        CALL   ext_1042, r2           ; 003C  C120 1042
        CALL   ext_1072, r2           ; 0040  C120 1072
        BRA    L_0028                 ; 0044  FFE2
L_0046:
        TST    r12                    ; 0046  50CC
        BGE    L_004C                 ; 0048  EA02
        ADD    r12, r15               ; 004A  10CF
L_004C:
        TST    r13                    ; 004C  50DD
        BGE    L_0052                 ; 004E  EA02
        ADD    r13, r15               ; 0050  10DF
L_0052:
        MOV    r8, r6                 ; 0052  8086
        AND    r8, #0x0010            ; 0054  5180 0010
        BNE    L_0074                 ; 0058  E71A
        DIVF   r13, r12               ; 005A  0DC1 00D0
        MULF   r13, r7                ; 005E  0D70 00D0
L_0062:
        AND    r6, #0x0F00            ; 0062  5160 0F00
        SHR    r6, #8                 ; 0066  0468
        MOV    r1, r13                ; 0068  801D
        MOV    r5, r6                 ; 006A  8056
        CALL   ext_10A4, r2           ; 006C  C120 10A4
        JMP    ext_1000               ; 0070  8100 1000
L_0074:
        SUB    r12, r13               ; 0074  20CD
        MOV    r13, r12               ; 0076  80DC
        BRA    L_0062                 ; 0078  FFE8
        .word  0x0000                 ; 007A  0000

; ==== Block 0920, table entry 9 ====
; Samples paced by EF7C, or comparison with a limit

        MOV    r13, r6                ; 0020  80D6
        AND    r13, #0x0F00           ; 0022  51D0 0F00
        SHR    r13, #8                ; 0026  04D8
        MOV    r11, r6                ; 0028  80B6
        AND    r11, #0x00F0           ; 002A  51B0 00F0
        BNE    L_0074                 ; 002E  E744
L_0030:
        LD     r5, [0xEF7C]           ; 0030  8550 EF7C
        AND    r5, #0x0020            ; 0034  5150 0020
        BNE    L_0030                 ; 0038  F7F6
        CLR    r12                    ; 003A  06C8
        ST     [r4], r12              ; 003C  94C4
        MOV    r3, #0xE940            ; 003E  8130 E940
        CALL   ext_106C, r2           ; 0042  C120 106C
        MOV    r3, #0xE940            ; 0046  8130 E940
        CALL   ext_106C, r2           ; 004A  C120 106C
        TST    r1                     ; 004E  5011
        BGE    L_0056                 ; 0050  EA04
        ADD    r1, #0x7004            ; 0052  1110 7004
L_0056:
        MOV    r5, r7                 ; 0056  8057
        CALL   ext_10A4, r2           ; 0058  C120 10A4
        INC    r7                     ; 005C  0672
        DEC    r13                    ; 005E  06D1
        BEQ    L_0070                 ; 0060  E80E
L_0062:
        LD     r5, [0xEF7C]           ; 0062  8550 EF7C
        AND    r5, #0x0020            ; 0066  5150 0020
        BEQ    L_0062                 ; 006A  F8F6
        ST     [r4], r12              ; 006C  94C4
        BRA    L_0030                 ; 006E  FFC0
L_0070:
        JMP    ext_1000               ; 0070  8100 1000
L_0074:
        SHR    r11, #4                ; 0074  04B4
        MOV    r1, r11                ; 0076  801B
        CALL   ext_10B8, r2           ; 0078  C120 10B8
        MOV    r8, r1                 ; 007C  8081
        MOV    r1, r13                ; 007E  801D
        CALL   ext_10B8, r2           ; 0080  C120 10B8
        SUB    r8, r1                 ; 0084  2081
        BGE    L_008A                 ; 0086  EA02
        NEG    r8                     ; 0088  0686
L_008A:
        MOV    r1, r7                 ; 008A  8017
        AND    r1, #0xF000            ; 008C  5110 F000
        SHR    r1, #12                ; 0090  041C
        AND    r7, #0x0FFF            ; 0092  5170 0FFF
        CALL   ext_10B8, r2           ; 0096  C120 10B8
        SUB    r8, r1                 ; 009A  2081
        BGT    L_00A4                 ; 009C  E206
        MOV    r1, #0x1000            ; 009E  8110 1000
        BRA    L_00A8                 ; 00A2  EF04
L_00A4:
        MOV    r1, #0x2000            ; 00A4  8110 2000
L_00A8:
        MOV    r5, r7                 ; 00A8  8057
        CALL   ext_10A4, r2           ; 00AA  C120 10A4
        BRA    L_0070                 ; 00AE  FFC0

; ==== Block 0970, table entry 13 ====
; Look for a "bad" mark (2000)

        MOV    r10, r6                ; 0020  80A6
        AND    r10, #0x0FF0           ; 0022  51A0 0FF0
        SHR    r10, #4                ; 0026  04A4
        MOV    r9, r7                 ; 0028  8097
        AND    r9, #0xF000            ; 002A  5190 F000
        SHR    r9, #12                ; 002E  049C
        AND    r7, #0x0FFF            ; 0030  5170 0FFF
        MOV    r8, r7                 ; 0034  8087
L_0036:
        MOV    r1, r10                ; 0036  801A
        CALL   ext_10B8, r2           ; 0038  C120 10B8
        INC    r10                    ; 003C  06A2
        CMP    r1, #0x2000            ; 003E  3110 2000
        BEQ    L_004C                 ; 0042  E808
        DEC    r9                     ; 0044  0691
        BNE    L_0036                 ; 0046  F7EE
        JMP    ext_127E               ; 0048  8100 127E
L_004C:
        JMP    ext_1282               ; 004C  8100 1282
