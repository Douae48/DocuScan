// Aperçu local pendant le geste. Le rendu validé reste celui d'OpenCV.
function drawPreview(canvas, source, points) {
    const cross = (a, b) => a[0] * b[1] - a[1] * b[0];
    const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
    const edges = points.map((p, i) => sub(points[(i + 1) % 4], p));
    if (edges.some((v, i) => cross(v, edges[(i + 1) % 4]) <= 0)) return false;

    // Même origine que order_points : le plus à gauche des deux points du haut.
    const top = [...points].sort((a, b) => a[1] - b[1]).slice(0, 2);
    const start = points.indexOf(top[0][0] < top[1][0] ? top[0] : top[1]);
    const [a, b, c, d] = points.slice(start).concat(points.slice(0, start));
    const dist = (p, q) => Math.hypot(...sub(p, q));
    const width = Math.max(dist(a, b), dist(d, c));
    const height = Math.max(dist(a, d), dist(b, c));
    if (Math.min(width, height) < 2) return false;
    const scale = 400 / Math.max(width, height);
    canvas.width = Math.max(2, Math.round(width * scale));
    canvas.height = Math.max(2, Math.round(height * scale));

    // Homographie inverse : du carré unité vers les quatre sommets de la photo.
    const bc = sub(b, c), dc = sub(d, c), delta = sub(sub(a, b), dc);
    const det = cross(bc, dc);
    const g = cross(delta, dc) / det, h = cross(bc, delta) / det;
    const ctx = canvas.getContext("2d");
    const out = ctx.createImageData(canvas.width, canvas.height);
    let dest = 0;
    for (let row = 0; row < canvas.height; row++) {
        const v = row / (canvas.height - 1);
        for (let col = 0; col < canvas.width; col++) {
            const u = col / (canvas.width - 1);
            const denominator = 1 + g * u + h * v;
            const wa = (1 - u - v) / denominator;
            const wb = (1 + g) * u / denominator, wd = (1 + h) * v / denominator;
            const x = Math.round(wa * a[0] + wb * b[0] + wd * d[0]);
            const y = Math.round(wa * a[1] + wb * b[1] + wd * d[1]);
            const src = 4 * (y * source.width + x);
            for (let k = 0; k < 4; k++) out.data[dest++] = source.data[src + k];
        }
    }
    ctx.putImageData(out, 0, 0);
    return true;
}
