`timescale 1ns/1ps
module divider_validation_tb;
logic clk=0,rst_n=0,start=0,busy,done;
logic signed [31:0] dividend=0,divisor=1,quotient;
logic cstart=0,cbusy,cdone;logic [31:0] numerator=0,denominator=1;logic [7:0] cquotient;
integer i,expected,checked=0;integer seed=20261123;
reg [31:0] expected_coord;
always #5 clk=~clk;
signed_divider_32 dut(.*);
coordinate_divider_8 cdut(.clk(clk),.rst_n(rst_n),.start(cstart),.busy(cbusy),.done(cdone),.numerator(numerator),.denominator(denominator),.quotient(cquotient));
task signed_case(input signed [31:0] a,input signed [31:0] b);
begin
@(negedge clk);dividend=a;divisor=b;start=1;
// Avoid a host integer-division trap in XSim 2019.1's reference evaluator.
if(b==0)expected=0;
else if(a==32'sh80000000 && b==-1)expected=32'sh80000000;
else expected=a/b;
@(negedge clk);start=0;wait(done);@(negedge clk);
if(quotient!==expected)$fatal(1,"signed divider %d/%d got=%d expected=%d",a,b,quotient,expected);
checked=checked+1;
end endtask
initial begin
repeat(5) @(negedge clk);rst_n=1;
signed_case(0,0);signed_case(1,0);signed_case(32'sh80000000,1);signed_case(32'sh80000000,-1);
signed_case(2147483647,-1);signed_case(32'sh80000000,2147483647);
for(i=0;i<400;i=i+1)signed_case($random(seed),$random(seed));
for(i=0;i<400;i=i+1)begin
@(negedge clk);numerator=$random(seed);denominator=($random(seed)&32'h7fffffff)+1;cstart=1;
expected_coord=numerator/denominator;if(expected_coord>255)expected_coord=255;
@(negedge clk);cstart=0;wait(cdone);@(negedge clk);
if(cquotient!==expected_coord[7:0])$fatal(1,"coordinate divider got=%d expected=%d",cquotient,expected_coord);
end
$display("DIVIDER_VALIDATION_PASS signed_cases=%d coordinate_cases=400",checked);$finish;
end
initial begin #10000000;$fatal(1,"divider watchdog");end
endmodule
