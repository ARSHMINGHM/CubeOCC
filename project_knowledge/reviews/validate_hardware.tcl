# Fresh OOC synthesis and implementation of the active default UART top.
set root [file normalize [file join [file dirname [info script]] ../..]]
set out [file join $root project_knowledge reviews hardware_validation]
file mkdir $out
set_param general.maxThreads 4
create_project -in_memory -part xc7a35tcpg236-1
set_property include_dirs [list [file join $root rtl]] [current_fileset]
foreach source {roi_start_detector projective_warp_160x120 grayscale_grid_8x8 grid_corner_frame_guard roi_warp_grid_pipeline directional_dual_polynomial_sampler cubeocc_dual_classifier_top uart_tx_byte cubeocc_uart_frame_streamer cubeocc_uart_stream_top} {
    read_verilog -sv [file join $root rtl ${source}.sv]
}
synth_design -top cubeocc_uart_stream_top -part xc7a35tcpg236-1 -mode out_of_context -generic CLASSIFIER_MODEL=2
create_clock -name processing_clock -period 10.000 [get_ports pclk]
report_utilization -file [file join $out synthesized_utilization.rpt]
report_timing_summary -file [file join $out synthesized_timing.rpt]
check_timing -verbose -file [file join $out clock_checks.rpt]
opt_design
place_design
phys_opt_design
route_design
report_utilization -file [file join $out routed_utilization.rpt]
report_timing_summary -file [file join $out routed_timing.rpt]
report_drc -file [file join $out routed_drc.rpt]
puts "REVIEW_HARDWARE_VALIDATION_COMPLETED"
exit
