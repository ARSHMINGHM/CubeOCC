`timescale 1ns/1ps
module rgb_frame_sampler_tb;
    logic clk=0, rst_n=1, pixel_valid=0, frame_ready=0;
    logic [23:0] pixel_rgb=0;
    wire pixel_ready, frame_valid;
    wire [191:0] symbols;
    rgb_frame_sampler dut (.*);
    always #5 clk=~clk;

    localparam integer MAX_FRAMES = 512;
    reg [23:0] pixels [0:MAX_FRAMES*19200-1];
    reg [14:0] reference_r [0:MAX_FRAMES*64-1], reference_g [0:MAX_FRAMES*64-1], reference_b [0:MAX_FRAMES*64-1];
    reg [2:0] reference_symbol [0:MAX_FRAMES*64-1];
    reg [32:0] reference_score [0:MAX_FRAMES*64-1][0:7];
    reg [191:0] reference_frame [0:MAX_FRAMES-1];
    integer observed_samples [0:63];
    string pixel_file, cell_file;
    integer num_frames, fd, parsed, extra, i, j, k, timeout;
    integer cell_csv, frame_csv;
    integer accepted=0, checked=0, issued=0, produced=0, cycle=0;
    integer stalls=0, input_blocked=0, source_bubbles=0, output_wait=0;
    integer raster_index, x, y, expected_cell, expected_index;
    bit offered=0, expected_sample;

    task automatic reset_and_quiet;
        @(negedge clk); rst_n=0; pixel_valid=0; frame_ready=0;
        #1;
        if (pixel_ready !== 0 || frame_valid !== 0) $fatal(1,"Active handshake in reset");
        repeat (2) @(negedge clk);
        rst_n=1;
        repeat (700) begin
            @(posedge clk);
            if (pixel_ready !== 1 || frame_valid !== 0) $fatal(1,"Stale frame after reset");
        end
    endtask

    task automatic send_constant(input integer count);
        integer p;
        for (p=0;p<count;p=p+1) begin
            @(negedge clk); pixel_valid=1; pixel_rgb=24'hffffff;
            @(posedge clk);
            if (pixel_ready !== 1) $fatal(1,"Directed raster unexpectedly blocked");
        end
        @(negedge clk); pixel_valid=0;
    endtask

    initial begin
        if (!$value$plusargs("PIXELS=%s",pixel_file) || !$value$plusargs("CELLS=%s",cell_file) ||
            !$value$plusargs("FRAMES=%d",num_frames) || num_frames<1 || num_frames>MAX_FRAMES)
            $fatal(1,"Invalid fixture arguments");
        $readmemh(pixel_file,pixels,0,num_frames*19200-1);
        fd=$fopen(cell_file,"r");
        if (!fd) $fatal(1,"Cannot open cell reference");
        for (i=0;i<num_frames*64;i=i+1) begin
            parsed=$fscanf(fd,"%h %h %h %h %h %h %h %h %h %h %h %h",
                           reference_r[i],reference_g[i],reference_b[i],reference_symbol[i],
                           reference_score[i][0],reference_score[i][1],reference_score[i][2],reference_score[i][3],
                           reference_score[i][4],reference_score[i][5],reference_score[i][6],reference_score[i][7]);
            if (parsed != 12) $fatal(1,"Missing reference cell %0d",i);
            reference_frame[i/64][(i%64)*3 +: 3]=reference_symbol[i];
        end
        parsed=$fscanf(fd,"%h",extra);
        if (!$feof(fd) || parsed==1) $fatal(1,"Extra cell reference data");
        $fclose(fd);

        reset_and_quiet();
        send_constant(1131); // includes center and edge samples of the first cell row
        reset_and_quiet();
        send_constant(19200);
        repeat (37) @(negedge clk); // cancel while cell scores are being evaluated
        reset_and_quiet();
        send_constant(19200);
        timeout=0;
        while (!frame_valid && timeout<1000) begin @(negedge clk); timeout=timeout+1; end
        if (!frame_valid || symbols !== {64{3'd7}}) $fatal(1,"Directed white frame failed");
        repeat (17) begin
            @(negedge clk);
            if (!frame_valid || pixel_ready || symbols !== {64{3'd7}}) $fatal(1,"Directed output changed during stall");
        end
        reset_and_quiet();

        cell_csv=$fopen("rtl_cells.csv","w");frame_csv=$fopen("rtl_frames.csv","w");
        if (!cell_csv || !frame_csv) $fatal(1,"Cannot open RTL result files");
        $fwrite(cell_csv,"frame,cell,sum_R,sum_G,sum_B,symbol,score_0,score_1,score_2,score_3,score_4,score_5,score_6,score_7\n");
        $fwrite(frame_csv,"frame,symbols_hex\n");
        for (i=0;i<64;i=i+1) observed_samples[i]=0;
        while (checked<num_frames) begin
            @(negedge clk); cycle=cycle+1;
            frame_ready=(output_wait>=37);
            if (!offered && accepted<num_frames*19200 && cycle%73>=4) offered=1;
            pixel_valid=offered;
            pixel_rgb=offered ? pixels[accepted] : 24'hxxxxxx;
            @(posedge clk);
            if (pixel_valid && pixel_ready) begin
                raster_index=accepted%19200;x=raster_index%160;y=raster_index/160;
                expected_cell=(y/15)*8+x/20;
                expected_sample=((x%20-10)*(x%20-10)+(y%15-7)*(y%15-7)<=25);
                if (dut.raster_cell !== expected_cell[5:0] || dut.sampled !== expected_sample)
                    $fatal(1,"Pixel geometry mismatch at accepted pixel %0d",accepted);
                if (dut.sampled) observed_samples[expected_cell]=observed_samples[expected_cell]+1;
                accepted=accepted+1;offered=0;
            end else if (pixel_valid) input_blocked=input_blocked+1;
            else if (pixel_ready) source_bubbles=source_bubbles+1;

            if (dut.state==1 && dut.classifier_ready) begin
                if (issued>=64 || dut.classify_cell !== issued[5:0]) $fatal(1,"Cell issue ordering failed");
                expected_index=checked*64+issued;
                if (observed_samples[issued]!=81 || dut.sums_r[issued] !== reference_r[expected_index] ||
                    dut.sums_g[issued] !== reference_g[expected_index] || dut.sums_b[issued] !== reference_b[expected_index])
                    $fatal(1,"Cell sums mismatch frame %0d cell %0d",checked,issued);
                issued=issued+1;
            end
            if (dut.state==2 && dut.classifier_valid) begin
                if (produced>=64 || dut.classify_cell !== produced[5:0]) $fatal(1,"Cell result ordering failed");
                expected_index=checked*64+produced;
                if (dut.classifier_symbol !== reference_symbol[expected_index]) $fatal(1,"Cell symbol mismatch");
                $fwrite(cell_csv,"%0d,%0d,%0d,%0d,%0d,%0d",checked,produced,dut.sums_r[produced],
                        dut.sums_g[produced],dut.sums_b[produced],dut.classifier_symbol);
                for (k=0;k<8;k=k+1) begin
                    if (dut.classifier_scores[k*33 +: 33] !== reference_score[expected_index][k])
                        $fatal(1,"Score mismatch frame %0d cell %0d class %0d",checked,produced,k);
                    $fwrite(cell_csv,",%0d",$signed(dut.classifier_scores[k*33 +: 33]));
                end
                $fwrite(cell_csv,"\n");produced=produced+1;
            end
            if (frame_valid) begin
                if (symbols !== reference_frame[checked] || pixel_ready || issued!=64 || produced!=64)
                    $fatal(1,"Frame output mismatch frame %0d",checked);
                if (frame_ready) begin
                    $fwrite(frame_csv,"%0d,%048h\n",checked,symbols);
                    checked=checked+1;issued=0;produced=0;output_wait=0;
                    for (j=0;j<64;j=j+1) observed_samples[j]=0;
                end else begin output_wait=output_wait+1;stalls=stalls+1;end
            end
            if (cycle>num_frames*23000+1000) $fatal(1,"Stream timeout");
        end
        @(negedge clk);pixel_valid=0;frame_ready=1;
        repeat (700) begin
            @(posedge clk);
            if (frame_valid || !pixel_ready) $fatal(1,"Unexpected frame after drain");
        end
        $fclose(cell_csv);$fclose(frame_csv);
        if (input_blocked==0 || stalls!=num_frames*37 || source_bubbles==0 || accepted!=num_frames*19200)
            $fatal(1,"Incomplete handshake coverage");
        $display("PASS rgb_frame_sampler frames=%0d pixels=%0d cells=%0d scores=%0d output_stalls=%0d input_blocked=%0d source_bubbles=%0d",
                 checked,accepted,checked*64,checked*512,stalls,input_blocked,source_bubbles);
        $finish;
    end
endmodule
