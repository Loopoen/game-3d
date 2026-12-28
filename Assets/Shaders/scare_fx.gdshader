shader_type canvas_item;
// Hieu ung man hut ong gia: chop trang, toi mat dien, nhieu hat phim, vignette, lech mau (chromatic aberration), mat mau lanh.
// Dat tren ColorRect phu toan man hinh (CanvasLayer 100); chi bat khi dang hut.

uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float white : hint_range(0.0, 1.0) = 0.0;
uniform float black : hint_range(0.0, 1.0) = 0.0;
uniform float grain : hint_range(0.0, 1.0) = 0.0;
uniform float vignette : hint_range(0.0, 1.0) = 0.0;
uniform float aberration : hint_range(0.0, 1.0) = 0.0;
uniform float fear : hint_range(0.0, 1.0) = 0.0;

float hash12(vec2 p) {
	vec3 p3 = fract(vec3(p.xyx) * 0.1031);
	p3 += dot(p3, p3.yzx + 33.33);
	return fract((p3.x + p3.y) * p3.z);
}

void fragment() {
	vec2 uv = SCREEN_UV;
	vec2 c = uv - 0.5;
	float dist = length(c * vec2(1.0, 0.82));
	vec3 col;
	if (aberration > 0.001) {
		vec2 off = c * aberration * 0.022 * (0.35 + dist * 2.4);
		col.r = texture(screen_tex, uv + off).r;
		col.g = texture(screen_tex, uv).g;
		col.b = texture(screen_tex, uv - off).b;
	} else {
		col = texture(screen_tex, uv).rgb;
	}
	// mat mau lanh, bo mau dan ve xam xanh khi so hai
	if (fear > 0.001) {
		float l = dot(col, vec3(0.299, 0.587, 0.114));
		vec3 cold = mix(vec3(l), col, 0.42) * vec3(0.84, 0.95, 1.0);
		col = mix(col, cold, fear * clamp(1.0 - l * 1.15, 0.0, 1.0));
	}
	// toi dan bon goc man hinh
	float v = smoothstep(0.22, 0.78, dist);
	col *= 1.0 - clamp(vignette, 0.0, 1.0) * (0.25 + 0.75 * v) * v;
	// nhieu hat phim (24 khung/giay)
	if (grain > 0.001) {
		float fr = floor(TIME * 24.0);
		float n = hash12(floor(FRAGCOORD.xy * 0.8) + vec2(fr * 17.0, fr * 31.0));
		col += (n - 0.5) * (0.20 * grain);
	}
	col = mix(col, vec3(0.0), clamp(black, 0.0, 1.0));
	col = mix(col, vec3(1.0, 0.975, 0.94), clamp(white, 0.0, 1.0));
	COLOR = vec4(max(col, vec3(0.0)), 1.0);
}
