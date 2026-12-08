    `timescale 1ns / 1ps

    module traffic_light_controller_3_tb;
    reg clk;
    reg rst_n;

    wire N_s_red;
wire N_s_yellow;
wire N_s_green;
wire S_s_red;
wire S_s_yellow;
wire S_s_green;
wire S_l_red;
wire S_l_yellow;
wire S_l_green;
wire W_s_red;
wire W_s_yellow;
wire W_s_green;
wire E_s_red;
wire E_s_yellow;
wire E_s_green;
wire W_l_red;
wire W_l_yellow;
wire W_l_green;
wire E_l_red;
wire E_l_yellow;
wire E_l_green;
wire NE_l_red;
wire NE_l_green;
wire SW_l_red;
wire SW_l_green;

    traffic_light_controller_3 uut (
    .clk    (clk),
    .rst_n  (rst_n),
    .N_s_red   (N_s_red),
    .N_s_yellow   (N_s_yellow),
    .N_s_green   (N_s_green),
    .S_s_red   (S_s_red),
    .S_s_yellow   (S_s_yellow),
    .S_s_green   (S_s_green),
    .S_l_red   (S_l_red),
    .S_l_yellow   (S_l_yellow),
    .S_l_green   (S_l_green),
    .W_s_red   (W_s_red),
    .W_s_yellow   (W_s_yellow),
    .W_s_green   (W_s_green),
    .E_s_red   (E_s_red),
    .E_s_yellow   (E_s_yellow),
    .E_s_green   (E_s_green),
    .W_l_red   (W_l_red),
    .W_l_yellow   (W_l_yellow),
    .W_l_green   (W_l_green),
    .E_l_red   (E_l_red),
    .E_l_yellow   (E_l_yellow),
    .E_l_green   (E_l_green),
    .NE_l_red   (NE_l_red),
    .NE_l_green   (NE_l_green),
    .SW_l_red   (SW_l_red),
    .SW_l_green   (SW_l_green)
);

    // 时钟生成
    initial begin
        clk = 1'b0;
        forever #10 clk = ~clk;  // 10ns周期
    end

    initial begin
        $dumpfile("traffic_light_controller_3.vcd");                // 输出文件名，可改
        $dumpvars(0, traffic_light_controller_3_tb); // 0 表示递归包含子模块所有信号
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
