`timescale 1ns/1ps
module axis_stall_negative_tb;
logic pclk=0,rst_n=0,vsync=1,href=0;logic [7:0] pixel_data=0;
logic [7:0] m_axis_tdata;logic m_axis_tvalid,m_axis_tready=0,m_axis_tlast,m_axis_tuser;
always #5 pclk=~pclk;dvp_to_axis dut(.*);
initial begin
repeat(4) @(negedge pclk);rst_n=1;vsync=0;href=1;pixel_data=8'h12;
@(negedge pclk);if(!m_axis_tvalid || m_axis_tdata!=8'h12)$fatal(1,"setup missing");
pixel_data=8'h34;
@(negedge pclk);if(m_axis_tdata!=8'h12)$fatal(1,"B07 REPRODUCED: stalled AXI beat changed from 12 to %h",m_axis_tdata);
$display("AXI STALL PASS");$finish;end
endmodule
