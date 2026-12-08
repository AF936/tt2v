`timescale 1ns / 1ps

module traffic_light_controller_2 (
    input        clk,
    input        rst_n,
    output reg   W_l_red,
    output reg   W_l_yellow,
    output reg   W_l_green,
    output reg   W_s_red,
    output reg   W_s_yellow,
    output reg   W_s_green,
    output reg   E_s_red,
    output reg   E_s_yellow,
    output reg   E_s_green,
    output reg   N_l_red,
    output reg   N_l_yellow,
    output reg   N_l_green
);

reg [3:0] Q;
wire D3;
wire D2;
wire D1;
wire D0;

// D flip-flop driver equations
assign D3 = (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]);
assign D2 = (Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]);
assign D1 = (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]);
assign D0 = (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]);

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        Q    <= 4'b0000;
        W_l_red <= 1'b1;
        W_l_yellow <= 1'b0;
        W_l_green <= 1'b0;
        W_s_red <= 1'b1;
        W_s_yellow <= 1'b0;
        W_s_green <= 1'b0;
        E_s_red <= 1'b1;
        E_s_yellow <= 1'b0;
        E_s_green <= 1'b0;
        N_l_red <= 1'b1;
        N_l_yellow <= 1'b0;
        N_l_green <= 1'b0;
    end else begin
        Q <= {D3, D2, D1, D0};
        W_l_red <= (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);
        W_l_yellow <= (Q[0] & ~Q[1] & Q[2] & Q[3]);
        W_l_green <= (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]);
        W_s_red <= (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);
        W_s_yellow <= (Q[0] & Q[1] & ~Q[2] & ~Q[3]);
        W_s_green <= (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]);
        E_s_red <= (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);
        E_s_yellow <= (Q[0] & Q[1] & ~Q[2] & ~Q[3]);
        E_s_green <= (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]);
        N_l_red <= (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);
        N_l_yellow <= (~Q[0] & ~Q[1] & ~Q[2] & Q[3]);
        N_l_green <= (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & Q[2] & ~Q[3]);
    end
end

endmodule