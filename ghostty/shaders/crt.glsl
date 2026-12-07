// Green phosphor CRT for Ghostty: curved glass, scanlines, glow, vignette and a faint flicker.
// Tune the constants below; set any of them to 0.0 to turn that effect off.
// Ghostty reloads shaders with its config (cmd+shift+, on macOS).

const float CURVE    = 0.10;  // barrel distortion of the glass
const float SCAN     = 0.22;  // scanline darkness
const float SCAN_PX  = 3.0;   // scanline period in pixels (3.0 suits Retina; 2.0 for 1x screens)
const float GLOW     = 0.40;  // phosphor bloom around bright text
const float TINT     = 0.35;  // 0.0 keeps app colors, 1.0 is pure monochrome green
const float VIGNETTE = 0.30;  // darker edges
const float FLICKER  = 0.012; // brightness wobble
const vec3  PHOSPHOR = vec3(0.26, 1.0, 0.42);

vec2 curve(vec2 uv) {
    vec2 c = uv - 0.5;
    return 0.5 + c * (1.0 + CURVE * dot(c, c));
}

void mainImage(out vec4 fragColor, in vec2 fragCoord) {
    vec2 uv = curve(fragCoord / iResolution.xy);
    if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
        fragColor = vec4(0.0, 0.0, 0.0, 1.0);  // outside the glass
        return;
    }

    vec3 col = texture(iChannel0, uv).rgb;

    // bloom: average a small ring of samples and add the bright part back
    vec2 px = 1.5 / iResolution.xy;
    vec3 blur = vec3(0.0);
    for (int x = -2; x <= 2; x++) {
        for (int y = -2; y <= 2; y++) {
            blur += texture(iChannel0, uv + vec2(float(x), float(y)) * px).rgb;
        }
    }
    blur /= 25.0;
    col += max(blur - 0.15, 0.0) * GLOW;

    // tint toward phosphor green by luminance
    float lum = dot(col, vec3(0.299, 0.587, 0.114));
    col = mix(col, lum * PHOSPHOR * 1.25, TINT);

    // scanlines
    float line = 0.5 + 0.5 * sin(fragCoord.y * 6.2831853 / SCAN_PX);
    col *= mix(1.0, line, SCAN);

    // vignette
    vec2 v = uv * (1.0 - uv);
    col *= mix(1.0, pow(16.0 * v.x * v.y, 0.25), VIGNETTE);

    // flicker
    col *= 1.0 - FLICKER * (0.5 + 0.5 * sin(iTime * 55.0));

    fragColor = vec4(col, 1.0);
}
