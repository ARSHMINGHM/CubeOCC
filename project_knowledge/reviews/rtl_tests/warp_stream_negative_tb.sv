`timescale 1ns/1ps
module warp_stream_negative_tb;
logic pclk=0,rst_n=0,in_vsync=1,in_href=0;logic [7:0] in_gray=0;
logic rectify_enable=0;logic [9:0] tl_x=0,tr_x=159,br_x=159,bl_x=0;
logic [9:0] tl_y=0,tr_y=0,br_y=119,bl_y=119;
logic busy,out_vsync,out_href;logic [7:0] out_gray;logic out_frame_done;
always #5 pclk=~pclk;projective_warp_160x120 dut(.*);
integer i;
task send(input [7:0] gray,input bit gap);
begin
@(negedge pclk);in_vsync=0;
if(gap) @(negedge pclk);
for(i=0;i<19200;i=i+1)begin in_href=1;in_gray=gray;@(negedge pclk);end
in_href=0;in_vsync=1;repeat(3) @(negedge pclk);
end endtask
initial begin
repeat(4) @(negedge pclk);rst_n=1;
rectify_enable=1;send(40,1);
if(!busy)$fatal(1,"setup warp missing");
// B starts while A is processing. Extend B vertical active interval until A ends.
@(negedge pclk);in_vsync=0;
for(i=0;i<19200;i=i+1)begin in_href=1;in_gray=200;@(negedge pclk);end
in_href=0;wait(!busy);repeat(3) @(negedge pclk);
in_vsync=1;repeat(3) @(negedge pclk);
if(busy)begin
wait(out_href);@(negedge pclk);
if(out_gray!=200)$fatal(1,"G01 REPRODUCED: B EOF relaunches stale A pixel=%d expected=200",out_gray);
end else $fatal(1,"G01 dropped B, no output");
$display("WARP STREAM PASS");$finish;
end
initial begin #100000000;$fatal(1,"test watchdog");end
endmodule
