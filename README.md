# Nand2Tetris_Capstone_Project
# Hack Computer Lab — Nand to Tetris Capstone

A responsive, single-page website for the ETCNTC301 “Make the Computer Draw a Box” capstone. It is styled as a small project lab dashboard and includes a browser-based Hack assembler and CPU/screen emulator.

## Personal parameter

- `K = 01`
- `K mod 3 = 1`: the Python assembler reports invalid instructions with the original source line number.
- `K mod 4 = 1`: box width = `16 × (1 + 1) = 32` pixels = 2 screen words per row.
- Starting row = 1; height = 20 rows.
- First screen word = `SCREEN + 32 × 1 = 16416`.
- Last row is row 20; its two words are RAM[17024] and RAM[17025].

## Files

- `index.html` — website dashboard, in-browser assembler, and Hack CPU/screen emulator.
- `assembler.py` — standalone two-pass Python assembler.
- `Box.asm` — keyboard-controlled box program.
- `Box.hack` — assembled 16-bit machine code for `Box.asm`.
- `tests/test_assembler.py` — small regression tests for instruction encoding, labels, variables, and K-dependent error messages.

## Run the website

1. Keep `index.html`, `assembler.py`, `Box.asm`, `Box.hack`, and `README.md` in the same folder.
2. Open `index.html` in a modern browser (Chrome, Edge or Firefox).
3. Open **Part B** to edit or load an `.asm` file, click **Assemble**, inspect the machine code and symbol table, and download the generated `.hack` file.
4. Open **Part C**. The browser emulator loads the current assembly source. The CPU runs continuously. Focus the emulator screen and press a key, or hold the gold **HOLD KEY TO DRAW BOX** button. Release to erase the rectangle.

The website emulator runs the Hack machine code in JavaScript. It is intended for interactive demonstration; use the official Nand2Tetris Hardware Simulator and CPU Emulator when your course requires official tool evidence.

## Run the Python assembler

Python 3.9 or later is recommended. No third-party packages are required.

```bash
python assembler.py Box.asm Box.hack
```

If the output filename is omitted, the assembler writes a `.hack` file beside the input `.asm` file.

To verify the K-dependent error feature, try:

```asm
@2
D=A
BAD=Q
```

The assembler should report a message like `Line 3: invalid destination in 'BAD=Q'` and exit with a non-zero status instead of printing a Python traceback.

## Run the small tests

```bash
python -m unittest discover -s tests -v
```

## Put this on GitHub Pages

1. Copy the contents of this folder into `capstone/` inside your laboratory repository.
2. Commit and push the repository.
3. In GitHub, open **Settings → Pages** and select the branch/folder that contains the project website (for example, `main` and `/root` if `index.html` is at the repository root, or configure Pages for the repository root and open the `/capstone/` path).
4. Open the published `capstone/index.html` URL.

## Important course submission note

The Part A file uploader is a viewer and evidence organizer. It does **not** execute `.tst` files. Complete `CPU.hdl`, `Memory.hdl`, and `Computer.hdl` using your course chips, run `CPU.tst`, `Memory.tst`, and `Computer.tst` in the official Hardware Simulator, and include your own screenshots. Do not present placeholder evidence as passing test results.
