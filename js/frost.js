// Frosted cards without a live blur. Any element whose CSS sets --frost: 1 paints img/wall-frost.webp (the wall,
// pre-blurred) as its background; this lines that image up with the page wall behind it. backdrop-filter re-blurs
// on every scroll frame and made scrolling choppy; this runs once per layout change.
(() => {
    const place = () => {
        const html = document.documentElement;
        const wallWidth = Math.max(html.clientWidth, 1200);       // html background: top center / max(100%, 1200px)
        const wallLeft = (html.clientWidth - wallWidth) / 2;
        for (const el of document.querySelectorAll('body, body *')) {
            const css = getComputedStyle(el);
            if (css.getPropertyValue('--frost').trim() !== '1') continue;
            // The bounding box's centre is the element's centre even when the card is tilted.
            const r = el.getBoundingClientRect();
            const left = r.left + r.width / 2 - el.offsetWidth / 2 + scrollX + el.clientLeft;
            const top = r.top + r.height / 2 - el.offsetHeight / 2 + scrollY + el.clientTop;
            el.style.setProperty('--fx', `${wallLeft - left}px`);
            el.style.setProperty('--fy', `${-top}px`);
            el.style.setProperty('--fw', `${wallWidth}px`);
        }
    };
    let queued = false;
    const schedule = () => { if (!queued) { queued = true; requestAnimationFrame(() => { queued = false; place(); }); } };
    addEventListener('DOMContentLoaded', schedule);
    addEventListener('load', schedule);
    addEventListener('resize', schedule);
    document.fonts?.ready.then(schedule);
    new ResizeObserver(schedule).observe(document.documentElement);
})();
