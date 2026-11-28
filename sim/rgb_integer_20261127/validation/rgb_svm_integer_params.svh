// Generated parameters only; RTL implementation/simulation is a separate step.
localparam integer RGB_SVM_FRAC_BITS = 28;
localparam integer RGB_SVM_SAMPLE_COUNT = 81;
localparam integer RGB_SVM_MAX_SUM = 20655;
localparam integer RGB_SVM_SUM_W = 15;
localparam integer RGB_SVM_WEIGHT_W = 17;
localparam integer RGB_SVM_BIAS_W = 31;
localparam integer RGB_SVM_PRODUCT_W = 33;
localparam integer RGB_SVM_ACC_W = 33;
localparam logic signed [RGB_SVM_WEIGHT_W-1:0] RGB_SVM_W [0:7][0:2] = '{
    '{-17'sd19268, -17'sd35699, -17'sd15508},
    '{-17'sd23720, -17'sd48868, 17'sd53244},
    '{-17'sd37556, 17'sd43849, -17'sd40980},
    '{-17'sd30368, 17'sd53314, 17'sd18708},
    '{17'sd59407, -17'sd56609, -17'sd18575},
    '{17'sd34979, -17'sd65144, 17'sd54004},
    '{17'sd31308, 17'sd31030, -17'sd43150},
    '{17'sd9649, 17'sd14084, 17'sd10602}
};
localparam logic signed [RGB_SVM_BIAS_W-1:0] RGB_SVM_B [0:7] = '{31'sd363365800, -31'sd257460097, -31'sd248281088, -31'sd1021408718, -31'sd308321156, -31'sd626612838, -31'sd800277867, -31'sd683760562};
