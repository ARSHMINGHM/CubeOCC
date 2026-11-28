`timescale 1ns/1ps
module i2c_ack_negative_tb;
logic clk=0,rst_n=0,start=0;logic [15:0] reg_addr=0,reg_data=0;
logic busy,done,ack_error,scl;tri1 sda;
wire slave_ack=(dut.bit_cnt==8 && busy);
assign sda=slave_ack?1'b0:1'bz;
always #5 clk=~clk;i2c_master dut(.*);
initial begin
repeat(4) @(negedge clk);rst_n=1;start=1;
@(negedge clk);start=0;
wait(dut.bit_cnt==8);repeat(4) @(negedge clk);
if(dut.sda_oe || sda!==1'b0)$fatal(1,"B05 REPRODUCED: master drives ACK oe=%b sda=%b",dut.sda_oe,sda);
$display("I2C ACK PASS");$finish;end
endmodule
