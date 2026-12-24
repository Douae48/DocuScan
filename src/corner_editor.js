export default function ({parentElement, data, setStateValue}) {
    const stage = parentElement.querySelector(".stage");
    const photo = stage.querySelector("img");
    const polygon = stage.querySelector("polygon");
    const points = data.points.map(point => [...point]);
    const xmax = data.width - 1, ymax = data.height - 1;
    stage.style.maxWidth = 75 * data.width / data.height + "vh";
    if (photo.src !== data.photo) photo.src = data.photo;
    stage.querySelector("svg").setAttribute("viewBox", `0 0 ${xmax} ${ymax}`);

    const handles = [...stage.querySelectorAll("button")];
    function draw() {
        polygon.setAttribute("points", points.map(p => p.join(",")).join(" "));
        points.forEach(([x, y], i) => {
            handles[i].style.left = 100 * x / xmax + "%";
            handles[i].style.top = 100 * y / ymax + "%";
        });
    }

    handles.forEach((handle, i) => {
        function move(x, y) {
            points[i] = [Math.max(0, Math.min(xmax, x)), Math.max(0, Math.min(ymax, y))];
            draw();
        }
        handle.onpointerdown = event => {
            if (event.isPrimary) handle.setPointerCapture(event.pointerId);
        };
        handle.onpointermove = event => {
            if (!handle.hasPointerCapture(event.pointerId)) return;
            const rect = photo.getBoundingClientRect();
            move((event.clientX - rect.left) * xmax / rect.width,
                 (event.clientY - rect.top) * ymax / rect.height);
        };
        // Le tracé est local pendant le geste. Un seul calcul Python au relâchement.
        handle.onlostpointercapture = () => setStateValue("points", points);
        handle.onkeydown = event => {
            const step = event.shiftKey ? 10 : 1;
            const delta = {ArrowLeft: [-step, 0], ArrowRight: [step, 0],
                           ArrowUp: [0, -step], ArrowDown: [0, step]}[event.key];
            if (!delta) return;
            event.preventDefault();
            move(points[i][0] + delta[0], points[i][1] + delta[1]);
        };
        handle.onkeyup = event => {
            if (event.key.startsWith("Arrow")) setStateValue("points", points);
        };
    });
    draw();
}
