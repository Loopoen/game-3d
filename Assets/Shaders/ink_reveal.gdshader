shader_type canvas_item;
// Hien dan lop muc do (chu ky) tu trai sang phai, giong net but dang viet.
uniform float progress : hint_range(0.0, 1.3) = 0.0;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float w = UV.x * 0.62 + (1.0 - UV.y) * 0.28 + 0.045 * sin(UV.y * 46.0) + 0.02 * sin(UV.x * 70.0);
	float a = smoothstep(w - 0.035, w + 0.015, progress * 1.3);
	COLOR = vec4(c.rgb, c.a * a);
}
