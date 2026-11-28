# CubeOCC engineering review — 2026-11-23



## Scope and evidence

Repository structure, authoritative requirements, sender tools and checkers,
receiver top-level integration, ROI/warp/grid path, classifier/export/evaluation
flow, UART, camera control, build scripts and selected testbenches were reviewed.
Generated IP, binary captures, waveforms and all 8,194 tracked files were not
individually audited. This is an architectural and targeted source review,
not a formal verification or a new hardware qualification.
No production source was changed. Review test outputs are in sim/review_checks.


## Architecture

Sender: UTF-8/raw bytes -> optional Hamming/extended Hamming/BCH -> packed bits
and metadata -> frame mapper -> JSONL/PNG -> fullscreen player.
V1 uses 8x8 cells: four corner markers, one CLK, 59 coded payload bits.
START is all white. END leaves TL/TR/BL white and BR/CLK/payload off.

Receiver: grayscale DVP -> roi_start_detector -> projective_warp_160x120 ->
grayscale_grid_8x8 -> grid_corner_frame_guard -> classifier -> 64-cell result.
cubeocc_top selects the linear classifier. cubeocc_dual_classifier_top supports
directional polynomial models; cubeocc_uart_stream_top selects one and sends
15-byte UART packets. ECC decoding/file reconstruction is external by design.
HLS currently passes pixels through; it is not the current classifier engine.
Camera-2 ROI programming and abstract MIPI simulation exist separately; the
current receiver top is a single grayscale input, not an integrated dual-camera
physical design. MIPI simulation does not establish a physical CSI-2 receiver.


## Findings, ordered by impact

1. High: ACK phase drives SDA instead of leaving it released.
   rtl/i2c_master.sv:94-101
   SEND_BIT assigns sda_oe=1 every cycle. On ACK entry it overrides that to 0
   only when clk_cnt=0. The next cycle re-enables the output with sda_o=1,
   including the ACK sampling phase. A slave driving ACK low can contend with
   the master; simulation can produce X and real hardware has bus contention.
   Release SDA for the entire ninth bit, and implement open-drain high levels.
   The divider also uses /4 although SEND_BIT and WAIT_HIGH each last one
   CLK_DIV: default SCL is approximately 806 kHz, not the requested 400 kHz.
   Validate ACK/NACK and actual SCL period with a bus-level checker.

2. High: frame acquisition stops during warp processing.
   rtl/projective_warp_160x120.sv:240, 278-282, 371
   Writes and frame-start address reset happen only in WAIT_FRAME. During the
   iterative warp, incoming DVP pixels are ignored. Returning to WAIT_FRAME in
   the middle of a camera frame can also miss its start/reset; write_addr still
   holds the previous full-frame count. Real continuous camera traffic can lose
   optical frames. Image testbenches wait for output before sending the next
   image, so their success does not cover this scenario.
   Use camera timing guarantees, frame buffering/ping-pong acquisition or
   explicit whole-frame dropping/resynchronization; test uninterrupted input.

3. High, existing build evidence: the complete top fails a 100 MHz constraint.
   rtl/generated/uart_stream_resource_summary.json
   Stored OOC synthesis results: WNS -11.808 ns for both UART classifier tops.
   Packetizer alone passes. Existing documentation locates the long path in
   projective warp. These are historical synthesis results, not a fresh run.
   Pipeline the critical arithmetic or select a justified lower clock, then
   rerun synthesis and implementation timing. Clock changes must also update
   UART CLOCK_HZ, which refers to pclk in the current top.

4. High for scientific claims: evaluation truth/alignment is not independent.
   dataset/explore_directional_neighbors.py:53-57
   dataset/cell_error_report.py:85-99
   directional_reduction_latest/summary.json records all-set majority vote.
   Default truth uses the corpus, including held-out captures. Alignment uses
   observed output similarity to golden words. Capture-group CV alone cannot
   remove these dependencies or model-selection bias. Passing --golden-jsonl
   removes voted truth but does not remove golden-aware alignment.
   Freeze the model and test a new random payload/new capture session using
   exact sender truth and independent timestamps/sequence alignment. Include
   missing frames, ROI rejects, discards, BER and recovered-message success.

5. Medium: legacy DVP-to-AXI does not honor backpressure.
   rtl/dvp_to_axis.sv:32-68
   data_d/href_d update each cycle regardless of tready; tdata/tlast can change
   while tvalid=1 and tready=0. Pixels are lost and AXI stability is violated.
   This is a legacy/HLS route, not the current direct ROI receiver path.
   Add suitable buffering/overflow policy and assertions if this route is used.

6. Medium: regression setup is machine-specific and incomplete from scripts.
   run_uart_stream_sim.bat and run_uart_image_chain_sim.bat hardcode X:/xilinx.
   The image-chain test also needs a previously generated, ignored frame list.
   Vivado was unavailable at that location and no HDL simulator was discovered
   on PATH; no fresh HDL pass or timing result is claimed here.
   Add configurable tool discovery, documented Python dependencies and a single
   command that prepares required image/memory inputs before simulation.

7. Medium for timed transmission: player timing is approximate.
   sender/cubeocc_frame_player.py:134-139, 197-215
   Relative Tk after callbacks add rendering/IO overhead and are not synchronized
   to monitor refresh. Preview mode can contain only a subset of DATA images;
   playing it is not transmission of the complete source payload. START/END
   default holds are 1000 ms, requiring repeated-capture handling downstream.
   Use all images for full transmission; verify actual display/capture timing
   and CLK-based duplicate handling in the eventual external decoder.

8. Documentation/maintainability gaps.
   Root README describes an early plan rather than the current receiver/UART.
   Older audit notes quote 60 payload bits by excluding only corners, whereas
   authoritative V1 requires 59 after reserving CLK. Distinguish classification
   cell counts from useful coded throughput. Generated build artifacts and
   experiment outputs coexist with sources, making a fresh build less obvious.
   Document the default top/model, current limitations, tool versions and exact
   reproducible commands in the root README.


## Verification performed in this review

PASS: parsed all 40 Python source files in sender/dataset/camera_sim with ast.
PASS: generated V1 no_ecc and hamming_15_11 outputs for a small text payload.
PASS: no-ECC checker recovered the original bytes.
PASS: Hamming checker decoded 14 codewords cleanly.
PASS: frame mapping checker reconstructed 210 encoded bits from four DATA frames.
These clean-input smoke tests do not validate every ECC mode, correction under
injected errors, GUI behavior, real optical timing, or HDL behavior.
Existing UART/image-chain success lines in documentation were not rerun.


## Recommended order

Fix I2C electrical/ACK behavior and divider; test continuous camera acquisition;
close timing for the selected clock; make regression inputs/tool setup portable;
freeze the classifier and run an independent sender-to-recovered-message test.
Only then compare new feature families or extend RGB/dual-camera operation.
