`timescale 1ns/1ps
module dual_stall_negative_tb;
logic clk=0,rst_n=0,grid_pixel_valid=0;logic [7:0] grid_pixel_gray=0;
logic [5:0] grid_cell=0;logic [2:0] grid_col=0,grid_row=0;
logic [9:0] grid_pixel_x=0,grid_pixel_y=0;
logic grid_frame_done=0,roi_valid=1,guard_frame_checked=0,guard_start=0,guard_data_valid=0,guard_end=0,guard_discarded=0;
logic valid;logic [63:0] word;logic [2:0] kind;
always #5 clk=~clk;
directional_dual_polynomial_sampler dut(.clk(clk),.rst_n(rst_n),.grid_pixel_valid(grid_pixel_valid),.grid_pixel_gray(grid_pixel_gray),.grid_cell(grid_cell),.grid_col(grid_col),.grid_row(grid_row),.grid_pixel_x(grid_pixel_x),.grid_pixel_y(grid_pixel_y),.grid_frame_done(grid_frame_done),.roi_valid(roi_valid),.guard_frame_checked(guard_frame_checked),.guard_start(guard_start),.guard_data_valid(guard_data_valid),.guard_end(guard_end),.guard_discarded(guard_discarded),.results_valid(valid),.results_ready(1'b0),.symbols_old_poly(word),.symbols_pca30(),.symbols_kind(kind));
initial begin
repeat(5) @(negedge clk);rst_n=1;
@(negedge clk);grid_frame_done=1;guard_frame_checked=1;guard_start=1;
@(negedge clk);grid_frame_done=0;guard_frame_checked=0;guard_start=0;
wait(valid);@(negedge clk);if(word!==64'hffffffffffffffff || kind!==1)$fatal(1,"setup START result missing");
@(negedge clk);grid_frame_done=1;guard_frame_checked=1;guard_end=1;
@(negedge clk);grid_frame_done=0;guard_frame_checked=0;guard_end=0;
repeat(10000) @(negedge clk);
if(!valid || word!==64'hffffffffffffffff || kind!==1)$fatal(1,"B13 REPRODUCED: pending START overwritten while ready=0 kind=%d word=%h",kind,word);
$display("SAMPLER STALL PASS");$finish;
end
initial begin #1000000;$fatal(1,"sampler stall watchdog");end
endmodule
