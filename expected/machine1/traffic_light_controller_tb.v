    `timescale 1ns / 1ps

    module traffic_light_controller_tb;
    reg clk;
    reg rst_n;

    wire R_NS;
wire Y_NS;
wire G_NS;
wire R_EW;
wire Y_EW;
wire G_EW;

    traffic_light_controller uut (
    .clk    (clk),
    .rst_n  (rst_n),
    .R_NS   (R_NS),
    .Y_NS   (Y_NS),
    .G_NS   (G_NS),
    .R_EW   (R_EW),
    .Y_EW   (Y_EW),
    .G_EW   (G_EW)
);

    // clock generation
    initial begin
        clk = 1'b0;
        forever #10 clk = ~clk;  // 10 ns period
    end

    initial begin
        $dumpfile("traffic_light_controller.vcd");                // dump file, rename if needed
        $dumpvars(0, traffic_light_controller_tb); // 0 = include all signals recursively
    end

    // reset and simulation control
    initial begin
        rst_n = 1'b0;  // start in reset
        #100;          // hold reset for 100 ns
        rst_n = 1'b1;  // release reset
        #1000;         // keep simulating
        $finish;
    end

    endmodule
