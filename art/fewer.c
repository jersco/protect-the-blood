// Takes corners out of a shape until it would be seen: for fewer.py. A corner only ever moves onto a neighbour, so
// every corner that is left is one of the old ones, with its bones, stuff and light. How far off a shape gets is measured
// in all that a corner has at once: place, normal, texture, light (Garland and Heckbert's quadrics in many dimensions).
#include <math.h>
#include <stdlib.h>
#include <string.h>
#define D 12
typedef struct { double a[D * (D + 1) / 2], b[D], c, w; } Q;

static void add(Q *q, const Q *o) { for (int i = 0; i < D * (D + 1) / 2; i++) q->a[i] += o->a[i]; for (int i = 0; i < D; i++) q->b[i] += o->b[i]; q->c += o->c; q->w += o->w; }
static double off(const Q *q, const double *v) {
    double e = q->c; int k = 0;
    for (int i = 0; i < D; i++) { double s = 0; for (int j = 0; j < i; j++) s += q->a[k++] * v[j]; e += v[i] * (2 * s + q->a[k++] * v[i] + 2 * q->b[i]); }
    return e > 0 ? e : 0;
}
// The distance to the plane through p along the unit directions e1 and e2, times w.
static void plane(Q *q, const double *p, const double *e1, const double *e2, double w) {
    double p1 = 0, p2 = 0, pp = 0; int k = 0;
    for (int i = 0; i < D; i++) { p1 += p[i] * e1[i]; p2 += p[i] * e2[i]; pp += p[i] * p[i]; }
    for (int i = 0; i < D; i++) {
        for (int j = 0; j <= i; j++) q->a[k++] += w * ((i == j) - e1[i] * e1[j] - e2[i] * e2[j]);
        q->b[i] += w * (p1 * e1[i] + p2 * e2[i] - p[i]);
    }
    q->c += w * (pp - p1 * p1 - p2 * p2); q->w += w;
}
static void cross(const double *a, const double *b, const double *c, double *n) {
    double u[3], v[3]; for (int i = 0; i < 3; i++) { u[i] = b[i] - a[i]; v[i] = c[i] - a[i]; }
    n[0] = u[1] * v[2] - u[2] * v[1]; n[1] = u[2] * v[0] - u[0] * v[2]; n[2] = u[0] * v[1] - u[1] * v[0];
}
typedef struct { double cost; int from, to; } Step;
static int by_cost(const void *a, const void *b) { double x = ((const Step *)a)->cost, y = ((const Step *)b)->cost; return x < y ? -1 : x > y; }

// v: n corners of D numbers; place: which corners are at one place (0..places); kind: corners of two kinds are never
// put together. Returns how many triangles are left in t.
int fewer(const double *v, const int *place, const int *kind, int n, int places, int *t, int m, double most, int room) {
    Q *q = calloc(n, sizeof(Q)), *rim = calloc(places, sizeof(Q));
    int *first = malloc((places + 1) * sizeof(int)), *list = malloc(m * 3 * sizeof(int)), *busy = malloc(places * sizeof(int)), *goes = malloc(n * sizeof(int));
    Step *steps = malloc((size_t)m * 6 * sizeof(Step));
    for (int k = 0; k < m; k++) {
        const double *p[3] = { v + D * t[3 * k], v + D * t[3 * k + 1], v + D * t[3 * k + 2] };
        double e1[D], e2[D], l = 0, d = 0, nn[3]; cross(p[0], p[1], p[2], nn);
        double area = 0.5 * sqrt(nn[0] * nn[0] + nn[1] * nn[1] + nn[2] * nn[2]) + 1e-12;
        for (int i = 0; i < D; i++) { e1[i] = p[1][i] - p[0][i]; l += e1[i] * e1[i]; } l = sqrt(l) + 1e-15;
        for (int i = 0; i < D; i++) e1[i] /= l;
        for (int i = 0; i < D; i++) { e2[i] = p[2][i] - p[0][i]; d += e2[i] * e1[i]; } l = 0;
        for (int i = 0; i < D; i++) { e2[i] -= d * e1[i]; l += e2[i] * e2[i]; } l = sqrt(l) + 1e-15;
        for (int i = 0; i < D; i++) e2[i] /= l;
        Q one; memset(&one, 0, sizeof one); plane(&one, p[0], e1, e2, area);
        for (int i = 0; i < 3; i++) add(&q[t[3 * k + i]], &one);
    }
    for (int round = 0; round < 60 && m > room; round++) {
        memset(first, 0, (places + 1) * sizeof(int));
        for (int i = 0; i < 3 * m; i++) first[place[t[i]] + 1]++;
        for (int i = 0; i < places; i++) first[i + 1] += first[i];
        for (int i = 0; i < places; i++) busy[i] = first[i];
        for (int i = 0; i < 3 * m; i++) list[busy[place[t[i]]]++] = i / 3;
        if (round == 0) for (int k = 0; k < m; k++) for (int i = 0; i < 3; i++) {
            // An edge that only one triangle has is a rim: what leaves its line costs.
            int a = t[3 * k + i], b = t[3 * k + (i + 1) % 3], c = 0, pa = place[a], pb = place[b];
            for (int s = first[pa]; s < first[pa + 1]; s++) { int *u = t + 3 * list[s]; for (int j = 0; j < 3; j++) c += place[u[j]] == pb; }
            if (c > 1) continue;
            double e[D] = { 0 }, f[D] = { 0 }, l = 0, p0[D] = { 0 }; const double *x = v + D * a, *y = v + D * b;
            for (int j = 0; j < 3; j++) { e[j] = y[j] - x[j]; l += e[j] * e[j]; p0[j] = x[j]; } if (l < 1e-14) continue;
            double r = sqrt(l); for (int j = 0; j < 3; j++) e[j] /= r;
            Q one; memset(&one, 0, sizeof one); plane(&one, p0, e, f, l * 0.5);
            // Only place counts here: the other numbers' share is taken out again.
            int z = 0; for (int g = 0; g < D; g++) for (int h = 0; h <= g; h++, z++) if (g > 2) one.a[z] = 0;
            add(&rim[pa], &one); add(&rim[pb], &one);
        }
        int some = 0;
        for (int p = 0; p < places; p++) {
            Step best = { 1e30, -1, -1 };
            for (int s = first[p]; s < first[p + 1]; s++) for (int j = 0; j < 3; j++) {
                int to = place[t[3 * list[s] + j]]; if (to == p) continue;
                // Each of the corners at p must have one at `to` that is its neighbour.
                double cost = off(&rim[p], v + D * t[3 * list[s] + j]), weight = rim[p].w; int fits = 1;
                // `to` as a place only: the rim's quadric has no other numbers.
                for (int a = first[p]; a < first[p + 1] && fits; a++) {
                    int *u = t + 3 * list[a], me = -1, on = -1;
                    for (int c = 0; c < 3; c++) if (place[u[c]] == p) me = u[c];
                    int seen = 0; for (int b = first[p]; b < a && !seen; b++) { int *o = t + 3 * list[b]; for (int c = 0; c < 3; c++) if (o[c] == me) seen = 1; }
                    if (!seen) {
                        for (int b = first[p]; b < first[p + 1] && on < 0; b++) { int *o = t + 3 * list[b]; if (o[0] != me && o[1] != me && o[2] != me) continue; for (int c = 0; c < 3; c++) if (place[o[c]] == to) on = o[c]; }
                        if (on < 0 || kind[on] != kind[me]) { fits = 0; break; }
                        cost += off(&q[me], v + D * on); weight += q[me].w;
                    }
                    // No triangle may turn over or become a needle's back.
                    int with = 0; for (int c = 0; c < 3; c++) with |= place[u[c]] == to;
                    if (with) continue;
                    const double *was[3], *now[3]; double n0[3], n1[3];
                    for (int c = 0; c < 3; c++) { was[c] = v + D * u[c]; now[c] = u[c] == me ? v + D * t[3 * list[s] + j] : was[c]; }
                    cross(was[0], was[1], was[2], n0); cross(now[0], now[1], now[2], n1);
                    double x = n0[0] * n1[0] + n0[1] * n1[1] + n0[2] * n1[2], l0 = n0[0] * n0[0] + n0[1] * n0[1] + n0[2] * n0[2], l1 = n1[0] * n1[0] + n1[1] * n1[1] + n1[2] * n1[2];
                    if (x < 0.35 * sqrt(l0 * l1) || l1 < 1e-18) fits = 0;
                }
                if (!fits) continue;
                cost = sqrt(cost / (weight + 1e-15));
                if (cost < best.cost) best = (Step){ cost, p, to };
            }
            if (best.from >= 0 && best.cost <= most) steps[some++] = best;
        }
        if (!some) break;
        qsort(steps, some, sizeof(Step), by_cost);
        memset(busy, 0, places * sizeof(int));
        for (int i = 0; i < n; i++) goes[i] = i;
        int done = 0;
        for (int s = 0; s < some && m - 2 * done > room; s++) {
            int p = steps[s].from, to = steps[s].to, free_ = 1;
            for (int a = first[p]; a < first[p + 1]; a++) for (int c = 0; c < 3; c++) free_ &= !busy[place[t[3 * list[a] + c]]];
            if (!free_) continue;
            for (int a = first[p]; a < first[p + 1]; a++) { int *u = t + 3 * list[a], me = -1, on = -1; for (int c = 0; c < 3; c++) { if (place[u[c]] == p) me = u[c]; if (place[u[c]] == to) on = u[c]; busy[place[u[c]]] = 1; } if (on >= 0 && goes[me] == me) { goes[me] = on; add(&q[on], &q[me]); } }
            add(&rim[to], &rim[p]); done++;
        }
        if (!done) break;
        int left = 0;
        for (int k = 0; k < m; k++) {
            int a = goes[t[3 * k]], b = goes[t[3 * k + 1]], c = goes[t[3 * k + 2]];
            if (place[a] == place[b] || place[b] == place[c] || place[c] == place[a]) continue;
            t[3 * left] = a; t[3 * left + 1] = b; t[3 * left + 2] = c; left++;
        }
        m = left;
    }
    free(q); free(rim); free(first); free(list); free(busy); free(goes); free(steps);
    return m;
}
