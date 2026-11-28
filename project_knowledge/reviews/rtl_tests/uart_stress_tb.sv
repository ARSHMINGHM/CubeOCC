`timescale 1ns/1ps

// UART loopback test. Decoding and message reconstruction happen only here,
// outside the synthesized FPGA design.
module uart_stress_tb;
    localparam integer CLKS_PER_BIT = 8;
    localparam integer PACKET_BYTES = 15;
    localparam [55:0] EXPECTED_MESSAGE = 56'h437562654f4343; // "CubeOCC"

    logic clk = 0, rst_n = 0;
    logic frame_valid = 0;
    logic [2:0] frame_kind = 0;
    logic [63:0] frame_symbols = 0;
    logic frame_ready, tx, busy, overflow;
    logic [7:0] packet [0:PACKET_BYTES-1];
    logic [63:0] decoded_word;
    logic [58:0] decoded_payload;
    logic [55:0] decoded_message;
    integer packet_index, bit_index, cell_index, payload_index;
    integer failures = 0;
    logic [7:0] checksum;
    logic [63:0] data_word;

    always #5 clk = ~clk;

    cubeocc_uart_frame_streamer #(
        .CLOCK_HZ(80), .BAUD(10), .MODEL_ID(8'd2)
    ) dut (
        .clk(clk), .rst_n(rst_n), .frame_valid(frame_valid),
        .frame_kind(frame_kind), .frame_symbols(frame_symbols),
        .frame_ready(frame_ready), .tx(tx), .busy(busy), .overflow(overflow)
    );

    task automatic send_frame(input [2:0] kind, input [63:0] symbols);
        begin
            while (!frame_ready) @(posedge clk);
            @(negedge clk);
            frame_kind = kind;
            frame_symbols = symbols;
            frame_valid = 1;
            @(negedge clk);
            frame_valid = 0;
        end
    endtask

    task automatic receive_byte(output [7:0] value);
        integer sample_index;
        begin
            @(negedge tx);
            repeat (CLKS_PER_BIT + (CLKS_PER_BIT / 2)) @(posedge clk);
            for (sample_index = 0; sample_index < 8; sample_index = sample_index + 1) begin
                value[sample_index] = tx;
                repeat (CLKS_PER_BIT) @(posedge clk);
            end
            if (tx !== 1'b1) begin
                $display("UART stop-bit failure");
                failures = failures + 1;
            end
        end
    endtask

    task automatic receive_packet(input [2:0] expected_kind, input [7:0] expected_sequence);
        begin
            for (packet_index = 0; packet_index < PACKET_BYTES; packet_index = packet_index + 1)
                receive_byte(packet[packet_index]);

            if (packet[0] !== 8'hA5 || packet[1] !== 8'h5A ||
                packet[2] !== 8'd1 || packet[3] !== 8'd2 ||
                packet[4] !== expected_sequence || packet[5] !== {5'd0, expected_kind}) begin
                $display("UART header failure seq=%0d kind=%0d", packet[4], packet[5]);
                failures = failures + 1;
            end

            checksum = 0;
            for (packet_index = 2; packet_index <= 13; packet_index = packet_index + 1)
                checksum = checksum ^ packet[packet_index];
            if (checksum !== packet[14]) begin
                $display("UART checksum failure expected=%02h actual=%02h", checksum, packet[14]);
                failures = failures + 1;
            end

            decoded_word = {
                packet[6], packet[7], packet[8], packet[9],
                packet[10], packet[11], packet[12], packet[13]
            };
        end
    endtask


integer sent,received;
function automatic [63:0] testword(input integer i);
begin testword=64'h123456789abcdef0 ^ (64'h9e3779b97f4a7c15*i);end endfunction
initial begin
repeat(5) @(negedge clk);rst_n=1;
fork
begin for(sent=0;sent<260;sent=sent+1) send_frame(2,testword(sent)); end
begin for(received=0;received<260;received=received+1)begin
receive_packet(2,received[7:0]);
if(decoded_word!==testword(received)) failures=failures+1;
end end
join
if(overflow || failures) $fatal(1,"UART stress failures=%d overflow=%b",failures,overflow);
// Reset must cancel a packet and restore sequence numbering.
fork send_frame(2,64'h123); begin wait(busy);repeat(20) @(negedge clk);rst_n=0;end join
repeat(5) @(negedge clk);rst_n=1;repeat(5) @(negedge clk);
fork send_frame(2,64'hfedcba9876543210);receive_packet(2,0);join
if(decoded_word!==64'hfedcba9876543210 || failures)$fatal(1,"UART reset recovery failed");
$display("UART_STRESS_PASS packets=261 sequence_wrap=1 midpacket_reset=1");$finish;
end
initial begin #100000000;$fatal(1,"UART stress watchdog");end
endmodule
