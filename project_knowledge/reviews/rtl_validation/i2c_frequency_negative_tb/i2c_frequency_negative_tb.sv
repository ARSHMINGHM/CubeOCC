`timescale 1ns/1ps
module i2c_frequency_negative_tb;
logic clk=0,rst_n=0,start=0;logic [15:0] reg_addr=0,reg_data=0;
logic busy,done,ack_error,scl;tri1 sda;time first_edge,period;
always #5 clk=~clk;i2c_master dut(.*);
initial begin
repeat(4) @(negedge clk);rst_n=1;start=1;@(negedge clk);start=0;
@(posedge scl);first_edge=$time;@(posedge scl);period=$time-first_edge;
if(period<2490 || period>2510)$fatal(1,"B06 REPRODUCED: SCL period=%0t expected=2500ns",period);
$display("I2C FREQUENCY PASS");$finish;end
endmodule
