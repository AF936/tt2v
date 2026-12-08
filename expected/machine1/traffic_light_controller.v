`timescale 1ns / 1ps

module traffic_light_controller (
    input        clk,
    input        rst_n,
    output reg   R_NS,
    output reg   Y_NS,
    output reg   G_NS,
    output reg   R_EW,
    output reg   Y_EW,
    output reg   G_EW
);

reg [3:0] Q;
wire D3;
wire D2;
wire D1;
wire D0;

// D flip-flop driver equations
assign D3 = (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);
assign D2 = (Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (Q[0] & ~Q[1] & Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);
assign D1 = (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]) | (Q[0] & Q[1] & Q[2] & Q[3]);
assign D0 = (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (~Q[0] & Q[1] & ~Q[2] & Q[3]) | (~Q[0] & ~Q[1] & Q[2] & Q[3]) | (~Q[0] & Q[1] & Q[2] & Q[3]);

always @(posedge clk or negedge rst_n) begin
    if (!rst_n) begin
        Q    <= 4'b0000;
        R_NS <= 1'b1;
        Y_NS <= 1'b0;
        G_NS <= 1'b0;
        R_EW <= 1'b1;
        Y_EW <= 1'b0;
        G_EW <= 1'b0;
    end else begin
        Q <= {D3, D2, D1, D0};
        R_NS <= (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]);
        Y_NS <= (~Q[0] & ~Q[1] & ~Q[2] & Q[3]);
        G_NS <= (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & Q[2] & ~Q[3]);
        R_EW <= (~Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & Q[2] & ~Q[3]) | (~Q[0] & Q[1] & Q[2] & ~Q[3]) | (Q[0] & Q[1] & Q[2] & ~Q[3]) | (~Q[0] & ~Q[1] & ~Q[2] & Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & Q[3]);
        Y_EW <= (Q[0] & Q[1] & ~Q[2] & ~Q[3]);
        G_EW <= (~Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (Q[0] & ~Q[1] & ~Q[2] & ~Q[3]) | (~Q[0] & Q[1] & ~Q[2] & ~Q[3]);
    end
end

endmodule