`timescale 1ns/1ps

// Real-image full-chain regression: camera pixels through PCA30 classifier,
// one-pin UART serialization, and an external testbench packet decoder.
module ideal_file_link_tb;
    localparam integer W = 160;
    localparam integer H = 120;
    localparam integer PIXELS = W * H;
    localparam integer FRAME_COUNT = 6;
    localparam integer CLKS_PER_BIT = 8;

    logic pclk = 0, rst_n = 0;
    logic cam_vsync = 1, cam_href = 0;
    logic [7:0] cam_pixel_data = 0;
    logic uart_tx;
    logic [7:0] packet [0:14];
    logic [7:0] checksum;
    logic [63:0] decoded_word;
    logic [7:0] frame_mem [0:PIXELS-1];
    integer row, col, frame_index, packet_index, sample_index;
    integer list_file, parsed, failures = 0;
    string line, mem_path;

    always #5 pclk = ~pclk;

    cubeocc_uart_stream_top #(
        .CLASSIFIER_MODEL(2), .CLOCK_HZ(80), .UART_BAUD(10)
    ) dut (
        .pclk(pclk), .rst_n(rst_n), .cam_vsync(cam_vsync),
        .cam_href(cam_href), .cam_pixel_data(cam_pixel_data), .uart_tx(uart_tx)
    );

    logic [63:0] expected_words [0:FRAME_COUNT-1];
    logic [2:0] expected_kinds [0:FRAME_COUNT-1];
    integer decoded_file;
    function automatic [63:0] expected_word(input integer index);expected_word=expected_words[index];endfunction
    function automatic [2:0] expected_kind(input integer index);expected_kind=expected_kinds[index];endfunction
    task automatic receive_byte(output [7:0] value);
        begin
            @(negedge uart_tx);
            repeat (CLKS_PER_BIT + (CLKS_PER_BIT / 2)) @(posedge pclk);
            for (sample_index = 0; sample_index < 8; sample_index = sample_index + 1) begin
                value[sample_index] = uart_tx;
                repeat (CLKS_PER_BIT) @(posedge pclk);
            end
            if (uart_tx !== 1'b1) failures = failures + 1;
        end
    endtask

    task automatic receive_and_check_packet(input integer index);
        begin
            for (packet_index = 0; packet_index < 15; packet_index = packet_index + 1)
                receive_byte(packet[packet_index]);
            decoded_word = {
                packet[6], packet[7], packet[8], packet[9],
                packet[10], packet[11], packet[12], packet[13]
            };
            checksum = 0;
            for (packet_index = 2; packet_index <= 13; packet_index = packet_index + 1)
                checksum = checksum ^ packet[packet_index];
            if (packet[0] !== 8'hA5 || packet[1] !== 8'h5A ||
                packet[2] !== 8'd1 || packet[3] !== 8'd2 ||
                packet[4] !== index[7:0] || packet[5] !== {5'd0, expected_kind(index)} ||
                packet[14] !== checksum || decoded_word !== expected_word(index)) begin
                $display("UART image mismatch frame=%0d kind=%0d word=%016h", index, packet[5], decoded_word);
                failures = failures + 1;
            end
        end
    endtask

    task automatic send_camera_frame;
        begin
            @(negedge pclk); cam_vsync = 0;
            for (row = 0; row < H; row = row + 1) begin
                for (col = 0; col < W; col = col + 1) begin
                    @(negedge pclk); cam_href = 1; cam_pixel_data = frame_mem[row*W+col];
                end
                @(negedge pclk); cam_href = 0; cam_pixel_data = 0;
            end
            @(negedge pclk); cam_vsync = 1;
        end
    endtask

    initial begin
        $readmemh("D:/occ_project/CubeOCC/project_knowledge/reviews/ideal_link_fixture/expected_words.mem",expected_words);
        $readmemh("D:/occ_project/CubeOCC/project_knowledge/reviews/ideal_link_fixture/expected_kinds.mem",expected_kinds);
        decoded_file=$fopen("decoded_words.csv","w");
        list_file = $fopen("D:/occ_project/CubeOCC/project_knowledge/reviews/ideal_link_fixture/frame_list.txt", "r");
        if (!list_file) $fatal(1, "Cannot open real-image frame list");
        repeat (5) @(posedge pclk);
        @(negedge pclk); rst_n = 1;

        for (frame_index = 0; frame_index < FRAME_COUNT; frame_index = frame_index + 1) begin
            line = "";
            parsed = $fgets(line, list_file);
            parsed = $sscanf(line, "%s", mem_path);
            if (parsed != 1 || mem_path == "---") $fatal(1, "Bad frame-list entry %0d", frame_index);
            $readmemh(mem_path, frame_mem);
            send_camera_frame();
            receive_and_check_packet(frame_index);
            $fwrite(decoded_file,"%0d,%0d,%016h\n",frame_index,packet[5],decoded_word);
        end

        $fclose(list_file);
        $fclose(decoded_file);
        $display("IDEAL_FILE_LINK_RESULT frames=6 packets=6 mismatches=%0d", failures);
        if (failures != 0) $fatal(1, "Full camera-to-UART regression failed");
        $finish;
    end
endmodule
