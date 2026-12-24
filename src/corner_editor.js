export default function ({parentElement, data, setStateValue}) {
    const stage = parentElement.querySelector(".stage");
    const photo = stage.querySelector("img");
    const polygon = stage.querySelector("polygon");
    const points = data.points.map(point => [...point]);
    const xmax = data.width - 1, ymax = data.height - 1;
    stage.style.maxWidth = 75 * data.width / data.height + "vh";
    if (photo.src !== data.photo) photo.src = data.photo;
    stage.querySelector("svg").setAttribute("viewBox", `0 0 ${xmax} ${ymax}`);

    const result = parentElement.querySelector(".result img");
    const live = parentElement.querySelector(".result canvas");
    const warning = parentElement.querySelector(".result span");
    live.hidden = true;
    result.hidden = !data.preview;
    warning.hidden = !!data.preview;
    if (data.preview) result.src = data.preview;
    let source, frame;
    function refreshPreview() {
        if (!photo.naturalWidth) return;
        if (!source) {
            const buffer = document.createElement("canvas");
            buffer.width = photo.naturalWidth;
            buffer.height = photo.naturalHeight;
            const context = buffer.getContext("2d");
            context.drawImage(photo, 0, 0);
            source = context.getImageData(0, 0, buffer.width, buffer.height);
        }
        const scaled = points.map(([x, y]) => [
            x / xmax * (source.width - 1), y / ymax * (source.height - 1)
        ]);
        const valid = drawPreview(live, source, scaled);
        result.hidden = true;
        live.hidden = !valid;
        warning.hidden = valid;
    }

    const handles = [...stage.querySelectorAll("button")];
    function draw() {
        polygon.setAttribute("points", points.map(p => p.join(",")).join(" "));
        points.forEach(([x, y], i) => {
            handles[i].style.left = 100 * x / xmax + "%";
            handles[i].style.top = 100 * y / ymax + "%";
        });
    }

    // La loupe montre la photo sans le tracé ni les poignées.
    const lens = stage.querySelector(".lens");
    const ctx = lens.getContext("2d");
    function magnify(i) {
        if (!photo.naturalWidth || !photo.clientWidth) return;
        const [x, y] = points[i];
        lens.hidden = false;
        lens.style.left = x < xmax / 2 ? "auto" : "0";
        lens.style.right = x < xmax / 2 ? "0" : "auto";
        lens.style.top = Math.max(0, Math.min(photo.clientHeight - lens.offsetHeight,
            y / ymax * photo.clientHeight - lens.offsetHeight / 2)) + "px";
        const center = lens.width / 2;
        const zoom = 3 * lens.width / lens.clientWidth;
        const w = photo.clientWidth * zoom, h = photo.clientHeight * zoom;
        ctx.clearRect(0, 0, lens.width, lens.height);
        ctx.drawImage(photo, center - x / xmax * w, center - y / ymax * h, w, h);
        ctx.beginPath();
        ctx.moveTo(center - 22, center);
        ctx.lineTo(center + 22, center);
        ctx.moveTo(center, center - 22);
        ctx.lineTo(center, center + 22);
        for (const [color, width] of [["white", 6], ["#50298d", 3]]) {
            ctx.strokeStyle = color;
            ctx.lineWidth = width;
            ctx.stroke();
        }
    }
    function finish() {
        lens.hidden = true;
        setStateValue("points", points);
    }

    handles.forEach((handle, i) => {
        function move(x, y) {
            points[i] = [Math.max(0, Math.min(xmax, x)), Math.max(0, Math.min(ymax, y))];
            draw();
            cancelAnimationFrame(frame);
            frame = requestAnimationFrame(refreshPreview);
            magnify(i);
        }
        handle.onpointerdown = event => {
            if (!event.isPrimary) return;
            handle.setPointerCapture(event.pointerId);
            magnify(i);
        };
        handle.onpointermove = event => {
            if (!handle.hasPointerCapture(event.pointerId)) return;
            const rect = photo.getBoundingClientRect();
            move((event.clientX - rect.left) * xmax / rect.width,
                 (event.clientY - rect.top) * ymax / rect.height);
        };
        // Le tracé est local pendant le geste. Un seul calcul Python au relâchement.
        handle.onlostpointercapture = finish;
        handle.onkeydown = event => {
            const step = event.shiftKey ? 10 : 1;
            const delta = {ArrowLeft: [-step, 0], ArrowRight: [step, 0],
                           ArrowUp: [0, -step], ArrowDown: [0, step]}[event.key];
            if (!delta) return;
            event.preventDefault();
            move(points[i][0] + delta[0], points[i][1] + delta[1]);
        };
        handle.onkeyup = event => {
            if (event.key.startsWith("Arrow")) finish();
        };
    });
    draw();
    // Affichage local sans relancer Streamlit chaque seconde.
    const clock = parentElement.querySelector("time");
    const loaded = performance.now();
    function tick() {
        const seconds = Math.floor(data.elapsed + (performance.now() - loaded) / 1000);
        const two = value => String(value).padStart(2, "0");
        clock.textContent = two(Math.floor(seconds / 60)) + ":" + two(seconds % 60);
    }
    tick();
    const timer = setInterval(tick, 250);
    return () => {
        clearInterval(timer);
        cancelAnimationFrame(frame);
    };
}
