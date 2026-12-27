// Which triangle is seen in each pixel: for solid.py.
#include <math.h>
void draw(const float *p, const unsigned *t, int n, int w, int h, float *deep, int *who) {
    for (int i = 0; i < w * h; i++) { deep[i] = 1e30f; who[i] = -1; }
    for (int k = 0; k < n; k++) {
        const float *a = p + 3 * t[3 * k], *b = p + 3 * t[3 * k + 1], *c = p + 3 * t[3 * k + 2];
        float area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
        if (fabsf(area) < 1e-9f) continue;
        int x0 = (int)ceilf(fminf(a[0], fminf(b[0], c[0])) - 0.5f), x1 = (int)floorf(fmaxf(a[0], fmaxf(b[0], c[0])) - 0.5f);
        int y0 = (int)ceilf(fminf(a[1], fminf(b[1], c[1])) - 0.5f), y1 = (int)floorf(fmaxf(a[1], fmaxf(b[1], c[1])) - 0.5f);
        if (x0 < 0) x0 = 0; if (y0 < 0) y0 = 0; if (x1 >= w) x1 = w - 1; if (y1 >= h) y1 = h - 1;
        for (int y = y0; y <= y1; y++) for (int x = x0; x <= x1; x++) {
            float qx = x + 0.5f, qy = y + 0.5f;
            float u = ((b[0] - qx) * (c[1] - qy) - (b[1] - qy) * (c[0] - qx)) / area;
            float v = ((c[0] - qx) * (a[1] - qy) - (c[1] - qy) * (a[0] - qx)) / area;
            float s = 1.0f - u - v;
            if (u < 0 || v < 0 || s < 0) continue;
            float d = u * a[2] + v * b[2] + s * c[2];
            if (d < deep[y * w + x]) { deep[y * w + x] = d; who[y * w + x] = k; }
        }
    }
}
