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

    // 时钟生成
    initial begin
        clk = 1'b0;
        forever #10 clk = ~clk;  // 10ns周期
    end

    initial begin
        $dumpfile("traffic_light_controller.vcd");                // 输出文件名，可改
        $dumpvars(0, traffic_light_controller_tb); // 0 表示递归包含子模块所有信号
    end

    // 复位和仿真控制
    initial begin
        rst_n = 1'b0;  // 初始复位
        #100;          // 保持复位100ns
        rst_n = 1'b1;  // 释放复位
        #1000;         // 额外仿真
        $finish;
    end

    endmodule
