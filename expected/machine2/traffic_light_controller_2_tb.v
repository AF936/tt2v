    `timescale 1ns / 1ps

    module traffic_light_controller_2_tb;
    reg clk;
    reg rst_n;

    wire W_l_red;
wire W_l_yellow;
wire W_l_green;
wire W_s_red;
wire W_s_yellow;
wire W_s_green;
wire E_s_red;
wire E_s_yellow;
wire E_s_green;
wire N_l_red;
wire N_l_yellow;
wire N_l_green;

    traffic_light_controller_2 uut (
    .clk    (clk),
    .rst_n  (rst_n),
    .W_l_red   (W_l_red),
    .W_l_yellow   (W_l_yellow),
    .W_l_green   (W_l_green),
    .W_s_red   (W_s_red),
    .W_s_yellow   (W_s_yellow),
    .W_s_green   (W_s_green),
    .E_s_red   (E_s_red),
    .E_s_yellow   (E_s_yellow),
    .E_s_green   (E_s_green),
    .N_l_red   (N_l_red),
    .N_l_yellow   (N_l_yellow),
    .N_l_green   (N_l_green)
);

    // 时钟生成
    initial begin
        clk = 1'b0;
        forever #10 clk = ~clk;  // 10ns周期
    end

    initial begin
        $dumpfile("traffic_light_controller_2.vcd");                // 输出文件名，可改
        $dumpvars(0, traffic_light_controller_2_tb); // 0 表示递归包含子模块所有信号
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
