`timescale 1ns/1ps
module warp_identity_tb;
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
integer emitted=0,failures=0;reg [7:0] expected;
always @(negedge pclk) if(out_href)begin
expected=(emitted%160+3*(emitted/160))%256;
if(out_gray!==expected)begin failures=failures+1;if(failures<5)$display("IDENTITY mismatch index=%d got=%d expected=%d",emitted,out_gray,expected);end
emitted=emitted+1;
end
initial begin
repeat(4) @(negedge pclk);rst_n=1;rectify_enable=1;
@(negedge pclk);in_vsync=0;@(negedge pclk);
for(i=0;i<19200;i=i+1)begin in_href=1;in_gray=(i%160+3*(i/160))%256;@(negedge pclk);end
in_href=0;in_vsync=1;wait(out_frame_done);@(negedge pclk);
if(emitted!=19200 || failures)$fatal(1,"identity failures=%d emitted=%d",failures,emitted);
$display("WARP_IDENTITY_PASS pixels=19200");$finish;
end
initial begin #50000000;$fatal(1,"identity watchdog");end
endmodule
