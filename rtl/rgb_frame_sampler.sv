`timescale 1ns/1ps
// Fixed 160x120 raster. Every 19200 accepted RGB888 pixels forms one frame.
// pixel_rgb = {R,G,B}; symbols[3*cell +: 3] is the row-major RGB class.
// Source advances only on pixel_valid && pixel_ready. Reset restarts at (0,0).
module rgb_frame_sampler (
    input  logic         clk,
    input  logic         rst_n,
    input  logic         pixel_valid,
    output logic         pixel_ready,
    input  logic [23:0]  pixel_rgb,
    output logic         frame_valid,
    input  logic         frame_ready,
    output logic [191:0] symbols
);
    typedef enum logic [1:0] {COLLECT, ISSUE, WAIT_RESULT, OUTPUT_FRAME} state_t;
    state_t state;
    logic [14:0] sums_r [0:63], sums_g [0:63], sums_b [0:63];
    logic [4:0] local_x;
    logic [3:0] local_y;
    logic [2:0] cell_col, cell_row;
    logic [5:0] classify_cell;
    wire [5:0] raster_cell = {cell_row, cell_col};
    wire [4:0] dx = local_x >= 10 ? local_x-5'd10 : 5'd10-local_x;
    wire [3:0] dy = local_y >= 7 ? local_y-4'd7 : 4'd7-local_y;
    wire [7:0] dx_squared = dx*dx;
    wire [7:0] dy_squared = dy*dy;
    wire [8:0] distance_squared = {1'b0, dx_squared}+{1'b0, dy_squared};
    wire sampled = distance_squared <= 9'd25;
    wire last_pixel = local_x == 19 && cell_col == 7 && local_y == 14 && cell_row == 7;
    wire classifier_ready, classifier_valid;
    wire [2:0] classifier_symbol;
    wire [263:0] classifier_scores;
    integer i;

    assign pixel_ready = rst_n && state == COLLECT;
    rgb_svm_classifier classifier (
        .clk(clk), .rst_n(rst_n), .in_valid(state == ISSUE), .in_ready(classifier_ready),
        .sum_r(sums_r[classify_cell]), .sum_g(sums_g[classify_cell]), .sum_b(sums_b[classify_cell]),
        .out_valid(classifier_valid), .out_ready(state == WAIT_RESULT),
        .out_symbol(classifier_symbol), .out_scores(classifier_scores)
    );

    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            state <= COLLECT;
            local_x <= 0; local_y <= 0;
            cell_col <= 0; cell_row <= 0;
            classify_cell <= 0;
            frame_valid <= 0;
            symbols <= 0;
            for (i=0; i<64; i=i+1) begin
                sums_r[i] <= 0; sums_g[i] <= 0; sums_b[i] <= 0;
            end
        end else begin
            case (state)
                COLLECT: if (pixel_valid && pixel_ready) begin
                    if (sampled) begin
                        sums_r[raster_cell] <= sums_r[raster_cell]+{7'b0, pixel_rgb[23:16]};
                        sums_g[raster_cell] <= sums_g[raster_cell]+{7'b0, pixel_rgb[15:8]};
                        sums_b[raster_cell] <= sums_b[raster_cell]+{7'b0, pixel_rgb[7:0]};
                    end
                    if (local_x == 19) begin
                        local_x <= 0;
                        if (cell_col == 7) begin
                            cell_col <= 0;
                            if (local_y == 14) begin
                                local_y <= 0;
                                cell_row <= cell_row+1'b1;
                            end else local_y <= local_y+1'b1;
                        end else cell_col <= cell_col+1'b1;
                    end else local_x <= local_x+1'b1;
                    if (last_pixel) begin
                        classify_cell <= 0;
                        state <= ISSUE;
                    end
                end
                ISSUE: if (classifier_ready) state <= WAIT_RESULT;
                WAIT_RESULT: if (classifier_valid) begin
                    symbols[classify_cell*3 +: 3] <= classifier_symbol;
                    if (classify_cell == 63) begin
                        frame_valid <= 1;
                        state <= OUTPUT_FRAME;
                    end else begin
                        classify_cell <= classify_cell+1'b1;
                        state <= ISSUE;
                    end
                end
                OUTPUT_FRAME: if (frame_ready) begin
                    frame_valid <= 0;
                    state <= COLLECT;
                    for (i=0; i<64; i=i+1) begin
                        sums_r[i] <= 0; sums_g[i] <= 0; sums_b[i] <= 0;
                    end
                end
                default: state <= COLLECT;
            endcase
        end
    end
endmodule
