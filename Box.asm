// CAPSTONE: MAKE THE COMPUTER DRAW A BOX
// Personal number K = 01
// Start row = 1; height = 20 rows; width = 32 pixels (2 words per row).
// Screen row 1 begins at SCREEN + (32 * 1) = RAM[16416].
// Keyboard pressed: draw black; keyboard released: erase and keep polling.

(POLL_KEY)
    @KBD
    D=M
    @DRAW_BOX
    D;JGT
    @POLL_KEY
    0;JMP

(DRAW_BOX)
    // R13 points to the first word of screen row 1.
    @SCREEN
    D=A
    @32
    D=D+A
    @R13
    M=D

    // R14 stores the number of rows remaining.
    @20
    D=A
    @R14
    M=D

(DRAW_ROW)
    @R13
    A=M
    M=-1
    A=A+1
    M=-1

    @R13
    D=M
    @32
    D=D+A
    @R13
    M=D

    @R14
    MD=M-1
    @DRAW_ROW
    D;JGT

(WAIT_FOR_RELEASE)
    @KBD
    D=M
    @WAIT_FOR_RELEASE
    D;JGT
    @CLEAR_BOX
    0;JMP

(CLEAR_BOX)
    // Reset R13 to the first word of screen row 1.
    @SCREEN
    D=A
    @32
    D=D+A
    @R13
    M=D

    @20
    D=A
    @R14
    M=D

(CLEAR_ROW)
    @R13
    A=M
    M=0
    A=A+1
    M=0

    @R13
    D=M
    @32
    D=D+A
    @R13
    M=D

    @R14
    MD=M-1
    @CLEAR_ROW
    D;JGT

    @POLL_KEY
    0;JMP
