'use strict';

const panel = document.querySelector('#trip-map');
if (panel) {
    fetch(panel.dataset.url).then(response => {
        if (!response.ok) throw Error(response.statusText);
        return response.json();
    }).then(renderTrip).catch(error => {
        console.error(error);
        panel.textContent = 'Trip map unavailable.';
    });
}

function renderTrip({days, lines, stops, shapes, language}) {
    function element(parent, tag, text) {
        const node = document.createElement(tag);
        if (text) node.textContent = text;
        parent.append(node);
        return node;
    }
    panel.replaceChildren();
    const details = element(panel, 'details');
    details.open = true;
    element(details, 'summary', 'Trip map');
    const picker = element(details, 'select');
    picker.setAttribute('aria-label', 'Explore a day or journey');
    const canvas = element(details, 'div');
    canvas.className = 'trip-canvas';
    const info = element(details, 'div');
    info.className = 'trip-info';
    const map = L.map(canvas, {scrollWheelZoom: false, preferCanvas: true});
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
    }).addTo(map);
    if (panel.dataset.url === '/trips/kansai-2026.json') {
        map.attributionControl.addAttribution(
            'Station centres derived from <a href="https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2024.html">MLIT N02 (2024)</a> · <a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>');
    }
    const legs = days.flatMap(day => day.legs);
    const options = new Map();
    function option(parent, label, ids) {
        const key = JSON.stringify(ids);
        if (!options.has(key)) {
            element(parent, 'option', label).value = key;
            options.set(key, ids);
        }
    }
    option(picker, 'Whole trip', []);
    for (const day of days) {
        const group = element(picker, 'optgroup');
        group.label = day.date;
        const ids = day.legs.map(leg => legs.indexOf(leg));
        if (new Set(day.legs.map(x => x.journey)).size > 1) option(group, day.date, ids);
        for (const journey of new Set(day.legs.filter(x => x.mode !== 'gap').map(x => x.journey))) {
            const parts = ids.filter(i => legs[i].journey === journey);
            option(group, journey.replaceAll('-', ' '), parts);
            if (parts.length > 1) {
                for (const i of parts) {
                    const leg = legs[i];
                    option(group, '↳ ' + (lines[leg.line]?.name || leg.id), [i]);
                }
            }
        }
    }
    const anchors = [...document.querySelectorAll('[data-trip-legs]')];
    for (const anchor of anchors) {
        const ids = JSON.parse(anchor.dataset.tripLegs);
        option(picker, anchor.previousElementSibling?.textContent || 'Article section', ids);
    }

    const overview = L.latLngBounds();
    const paths = legs.map((leg, i) => {
        if (!leg.shape) return null;
        const feature = shapes[leg.shape];
        const path = L.polyline(feature.geometry.coordinates.map(([x,y]) => [y,x]), {
            dashArray: leg.mode === 'walk' ? '5 4' : null,
            attribution: feature.properties.attribution
                ? new Option(feature.properties.attribution).innerHTML : null
        }).addTo(map);
        path.bindTooltip(document.createTextNode(leg.journey.replaceAll('-', ' ')));
        path.on('click', () => show([i]));
        overview.extend(path.getBounds());
        return path;
    });
    const markers = new Map();
    for (const [id, stop] of Object.entries(stops)) {
        if (!stop.point) continue;
        const [x,y] = stop.point;
        const marker = L.circleMarker([y,x], {radius: 5, weight: 3, color: '#c51e32', fillColor: '#fff', fillOpacity: 1});
        marker.bindTooltip(document.createTextNode([stop.name, stop.en].filter(Boolean).join(' · ')));
        markers.set(id, marker);
        overview.extend(marker.getLatLng());
    }

    function show(ids) {
        picker.value = JSON.stringify(ids);
        info.replaceChildren();
        info.scrollTop = 0;
        const bounds = L.latLngBounds();
        const active = new Set(ids);
        const stations = new Set();
        let missing = 0;
        legs.forEach((leg, i) => {
            const selected = active.has(i);
            paths[i]?.setStyle({
                color: selected ? '#d21e35' : '#16647a',
                opacity: !ids.length || selected ? 0.95 : 0.12,
                weight: selected ? 5 : 3
            });
            if (!selected || leg.mode === 'gap') return;
            if (paths[i]) {
                paths[i].bringToFront();
                bounds.extend(paths[i].getBounds());
            } else missing++;
            const row = element(info, 'div');
            if (leg.line) {
                const line = lines[leg.line];
                const via = leg.via.map(id => stops[id]);
                leg.via.forEach(id => stations.add(id));
                const label = element(row, 'strong', line.name);
                label.lang = language;
                label.title = line.en || '';
                element(row, 'span', ' ' + via[0].name + ' → ' + via.at(-1).name).lang = language;
                row.title = via.map(stop => stop.en || stop.name).join(' → ');
                if (leg.confidence !== 'confirmed') element(row, 'small', ' · ' + leg.confidence);
                if (leg.next !== 'end') element(row, 'small', ' · ' + leg.next);
            } else row.textContent = leg.journey.replaceAll('-', ' ');
        });
        for (const [id, marker] of markers) {
            if (stations.has(id)) {
                marker.addTo(map);
                bounds.extend(marker.getLatLng());
            } else marker.remove();
        }
        if (!ids.length) {
            element(info, 'strong', days.length + ' days · ' + paths.filter(Boolean).length + ' mapped legs');
            element(info, 'div', legs.filter(l => l.line && !l.shape).length + ' transit legs without route geometry');
        } else if (!bounds.isValid()) {
            element(info, 'small', 'No mapped route for this section. Showing the trip overview.');
        } else if (missing) element(info, 'small', ids.every(i => !paths[i])
            ? 'Station locations only · track geometry unavailable.'
            : 'Some routes are not mapped yet.');
        const target = bounds.isValid() ? bounds : overview;
        if (target.isValid()) map.fitBounds(target, {
            padding: [26,26], maxZoom: 17,
            animate: !matchMedia('(prefers-reduced-motion: reduce)').matches && map.getZoom() != null
        });
        else map.fitWorld();
    }
    picker.onchange = () => show(options.get(picker.value));
    details.ontoggle = () => {
        if (details.open) {
            map.invalidateSize();
            show(options.get(picker.value));
        }
    };
    let current;
    function follow() {
        const anchor = anchors.filter(a => a.getBoundingClientRect().top <= innerHeight * 0.55).pop() || null;
        if (current === anchor) return;
        current = anchor;
        show(anchor ? JSON.parse(anchor.dataset.tripLegs) : []);
    }
    addEventListener('scroll', follow, {passive: true});
    addEventListener('resize', follow);
    follow();
}
