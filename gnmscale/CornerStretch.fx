// Stretches the top-left corner of the frame to the whole screen.
// For games patched to draw a small picture inside a 1280x720 buffer.

#include "ReShade.fxh"

float4 Stretch(float2 texcoord, float2 scale)
{
	return float4(tex2D(ReShade::BackBuffer, texcoord * scale).rgb, 1.0);
}

float4 PS_Stretch540(float4 position : SV_Position, float2 texcoord : TEXCOORD) : SV_Target
{
	return Stretch(texcoord, float2(960.0 / 1280.0, 540.0 / 720.0));
}

float4 PS_Stretch360(float4 position : SV_Position, float2 texcoord : TEXCOORD) : SV_Target
{
	return Stretch(texcoord, float2(640.0 / 1280.0, 360.0 / 720.0));
}

technique CornerStretch_960x540
{
	pass { VertexShader = PostProcessVS; PixelShader = PS_Stretch540; }
}

technique CornerStretch_640x360
{
	pass { VertexShader = PostProcessVS; PixelShader = PS_Stretch360; }
}
