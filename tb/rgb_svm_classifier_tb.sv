`timescale 1ns/1ps
module rgb_svm_classifier_tb;
    logic clk = 0, rst_n = 1;
    logic in_valid = 0, out_ready = 0;
    logic [14:0] sum_r = 0, sum_g = 0, sum_b = 0;
    wire in_ready, out_valid;
    wire [2:0] out_symbol;
    wire [263:0] out_scores;
    rgb_svm_classifier dut (.*);
    always #5 clk = ~clk;

    task automatic reset_and_check;
        @(negedge clk);
        rst_n = 0;
        in_valid = 0;
        #1;
        if ({in_ready,out_valid} !== 2'b00) $fatal(1, "Handshake active during reset");
        @(negedge clk);
        rst_n = 1;
        repeat (10) begin
            @(posedge clk);
            if ({in_ready,out_valid} !== 2'b10) $fatal(1, "Stale operation after reset");
        end
    endtask

    task automatic submit_tie;
        @(negedge clk);
        // For these sums classes 0 and 1 tie for first, above all other scores.
        sum_r = 4; sum_g = 4327; sum_b = 9859;
        in_valid = 1;
        @(posedge clk);
        if (in_ready !== 1) $fatal(1, "Directed input blocked");
        @(negedge clk);
        in_valid = 0;
    endtask

    integer fd, n_vectors, parsed, extra, idx, k;
    string vector_file;
    reg [14:0] next_r, next_g, next_b;
    reg [2:0] next_symbol, expected_symbol;
    reg [32:0] next_scores [0:7];
    reg [263:0] expected_scores;
    integer sent = 0, checked = 0, cycle = 0, accepted_cycle = 0;
    integer stall_cycles = 0, bubble_cycles = 0, simultaneous = 0;
    bit pending = 0, offered = 0;

    initial begin
        if (!$value$plusargs("VECTORS=%s", vector_file) ||
            !$value$plusargs("COUNT=%d", n_vectors) || n_vectors < 1) $fatal(1, "Missing vector path/count");
        fd = $fopen(vector_file, "r");
        if (!fd) $fatal(1, "Cannot open vectors: %s", vector_file);

        reset_and_check();
        // Cancel work before each of the eight class updates.
        for (idx = 0; idx < 8; idx = idx+1) begin
            submit_tie();
            repeat (idx) @(negedge clk);
            // Assert on a falling edge, with exactly idx class updates completed.
            rst_n = 0;
            reset_and_check();
        end
        submit_tie();
        repeat (8) @(posedge clk);
        @(negedge clk);
        if (out_valid !== 1 || out_symbol !== 3'd0 ||
            out_scores[0 +: 33] !== 33'd55925783 || out_scores[33 +: 33] !== 33'd55925783)
            $fatal(1, "Directed maximum-score tie failed");
        reset_and_check(); // drop a completed result while the consumer is stalled

        while (checked < n_vectors) begin
            @(negedge clk);
            cycle = cycle+1;
            // Long downstream stalls and intervals of source starvation.
            out_ready = (cycle % 113 >= 19);
            if (!offered && sent < n_vectors && (cycle % 41 >= 13)) begin
                parsed = $fscanf(fd, "%h %h %h %h %h %h %h %h %h %h %h %h",
                                 next_r,next_g,next_b,next_symbol,next_scores[0],next_scores[1],
                                 next_scores[2],next_scores[3],next_scores[4],next_scores[5],
                                 next_scores[6],next_scores[7]);
                if (parsed != 12) $fatal(1, "Malformed vector %0d", sent);
                offered = 1;
            end
            in_valid = offered;
            if (offered) begin
                sum_r = next_r; sum_g = next_g; sum_b = next_b;
            end else begin
                sum_r = 'x; sum_g = 'x; sum_b = 'x;
            end
            @(posedge clk);
            // Sample pre-NBA. Output is presented immediately after rising edge
            // accepted_cycle+8, hence visible before rising edge accepted_cycle+9.
            if (out_valid !== (pending && cycle-accepted_cycle >= 9))
                $fatal(1, "Unexpected valid/latency on vector %0d at cycle %0d", checked, cycle);
            if (out_valid) begin
                if (out_symbol !== expected_symbol) $fatal(1, "Vector %0d class %h expected %h", checked,out_symbol,expected_symbol);
                for (k = 0; k < 8; k = k+1)
                    if (out_scores[33*k +: 33] !== expected_scores[33*k +: 33])
                        $fatal(1,"Vector %0d class %0d score %h expected %h",checked,k,out_scores[33*k +: 33],expected_scores[33*k +: 33]);
                if (out_ready) begin
                    pending = 0;
                    checked = checked+1;
                end else stall_cycles = stall_cycles+1;
            end
            if (in_valid && in_ready) begin
                if (pending) $fatal(1, "Overwrote a pending vector");
                if (out_valid && out_ready) simultaneous = simultaneous+1;
                expected_symbol = next_symbol;
                for (k=0; k<8; k=k+1) expected_scores[k*33 +: 33] = next_scores[k];
                sent = sent+1;
                pending = 1;
                offered = 0;
                accepted_cycle = cycle;
            end else if (!in_valid && in_ready) bubble_cycles = bubble_cycles+1;
            if (cycle > 30*n_vectors+300) $fatal(1, "Handshake timeout");
        end
        parsed = $fscanf(fd, "%h", extra);
        if (!$feof(fd) || parsed == 1) $fatal(1, "Unexpected trailing vector data");
        $fclose(fd);
        @(negedge clk);
        in_valid = 0; out_ready = 1;
        repeat (12) begin
            @(posedge clk);
            if (out_valid !== 0 || in_ready !== 1) $fatal(1, "Spurious output after drain");
        end
        if (sent != n_vectors || stall_cycles == 0 || simultaneous == 0 || bubble_cycles == 0)
            $fatal(1, "Incomplete vector/handshake coverage");
        $display("PASS rgb_svm_classifier vectors=%0d scores=%0d stalled_cycles=%0d idle_ready_cycles=%0d simultaneous=%0d latency_edges=8",
                 checked, checked*8, stall_cycles, bubble_cycles, simultaneous);
        $finish;
    end
endmodule
