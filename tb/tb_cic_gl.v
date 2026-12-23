`timescale 1ns/1ps
module tb_gl;
  parameter NBITS = 4096;
  reg clk = 0, rst_n = 0, din = 0;
  reg [0:0] mem [0:NBITS-1];
  wire [7:0] uo, uio_out, uio_oe; wire [9:0] code_rtl; wire cv; wire [9:0] code_gl = {uio_out[1:0], uo};
  integer i, fg, fr;
  tt_um_cic2_decimator gl (.ui_in({6'b0, clk, din}), .uo_out(uo), .uio_in(8'b0), .uio_out(uio_out), .uio_oe(uio_oe), .ena(1'b1), .clk(clk), .rst_n(rst_n));
  cic_adc_out rtl (.clk(clk), .rst_n(rst_n), .din(din), .code(code_rtl), .code_valid(cv));
  always #488 clk = ~clk;
  initial begin
    $readmemb("stim.txt", mem);
    fg = $fopen("out_gl.txt", "w"); fr = $fopen("out_rtl.txt", "w");
    repeat (3) @(posedge clk); #1 rst_n = 1;
    for (i = 0; i < NBITS; i = i + 1) begin
      din = mem[i]; @(posedge clk); #2;
      if (cv) begin $fdisplay(fr, "%0d", code_rtl); $fdisplay(fg, "%0d", code_gl); end
    end
    repeat (2) @(posedge clk); $fclose(fg); $fclose(fr); $finish;
  end
endmodule
