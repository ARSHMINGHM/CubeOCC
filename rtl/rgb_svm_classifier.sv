`timescale 1ns/1ps
// One transaction is a cell's three unsigned sums, each in 0..81*255.
// Score k occupies out_scores[33*k +: 33] in signed two's complement.
module rgb_svm_classifier (
    input  logic         clk,
    input  logic         rst_n,
    input  logic         in_valid,
    output logic         in_ready,
    input  logic [14:0]  sum_r, sum_g, sum_b,
    output logic         out_valid,
    input  logic         out_ready,
    output logic [2:0]   out_symbol,
    output logic [263:0] out_scores
);
    `include "rgb_svm_integer_params.svh"

    logic busy;
    logic [2:0] class_idx, best_class;
    logic signed [RGB_SVM_SUM_W:0] r, g, b;
    logic signed [RGB_SVM_ACC_W-1:0] best_score;
    wire signed [RGB_SVM_PRODUCT_W-1:0] product_r = r * RGB_SVM_W[class_idx][0];
    wire signed [RGB_SVM_PRODUCT_W-1:0] product_g = g * RGB_SVM_W[class_idx][1];
    wire signed [RGB_SVM_PRODUCT_W-1:0] product_b = b * RGB_SVM_W[class_idx][2];
    wire signed [RGB_SVM_ACC_W-1:0] bias_ext = RGB_SVM_B[class_idx];
    wire signed [RGB_SVM_ACC_W-1:0] score = bias_ext + product_r + product_g + product_b;
    wire wins = (class_idx == 0) || (score > best_score);

    assign in_ready = rst_n && !busy && (!out_valid || out_ready);

    // Share the three multipliers across eight consecutive class cycles.
    always_ff @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            busy      <= 1'b0;
            out_valid <= 1'b0;
            class_idx <= 3'd0;
        end else if (busy) begin
            out_scores[class_idx*RGB_SVM_ACC_W +: RGB_SVM_ACC_W] <= score;
            if (wins) begin
                best_score <= score;
                best_class <= class_idx;
            end
            if (class_idx == 3'd7) begin
                out_symbol <= wins ? class_idx : best_class;
                out_valid <= 1'b1;
                busy <= 1'b0;
            end else begin
                class_idx <= class_idx + 1'b1;
            end
        end else if (in_ready) begin
            out_valid <= 1'b0;
            if (in_valid) begin
                r <= $signed({1'b0, sum_r});
                g <= $signed({1'b0, sum_g});
                b <= $signed({1'b0, sum_b});
                class_idx <= 3'd0;
                busy <= 1'b1;
            end
        end
    end
endmodule
