// Loaded only in the temporary playback page. The driver observes Heaps and
// dispatches ordinary canvas events. It never calls the game's movement APIs.
const report = document.getElementById('report');
const canvas = document.getElementById('webgl');
const result = {events: [], status: {}, visited: [], alarms: [], errors: []};
let startName = 'level' + job.number;
let expectedName = job.number === 12 ? 'ending' : 'level' + (job.number + 1);
const screenshots = new Set();
const guardStarts = new Map();
const guardsMoved = new Set();
const alarms = new Set();
const openedDoors = new Set();
const inventory = new Set();
const capturePoints = [['mid', 0.39], ['late', 0.74], ['end', 0.90]];
let hero, initial, heldEntity, enteredNext, nextHero, pendingImage;
let step = 0, frames = 0, attempts = 0, direction = 0, hp = 0;
let startedAt = 0, stepAt = 0, actionAt = 0, lastInput = 0;
let finished = false, pressedRestart = false, awaitingRestart = false;
let lastHint;

const seconds = () => Math.round((performance.now() - startedAt) / 100) / 10;
const tile = actor => [actor.cx, actor.cy];
const distance = (a, b) => Math.hypot(a.cx + a.xr - b.cx - b.xr, a.cy + a.yr - b.cy - b.yr);

function saveReport() {
    report.textContent = JSON.stringify(result);
}

function record(event, ...values) {
    result.events.push([seconds(), event, ...values]);
    saveReport();
}

function fail(error) {
    if (!finished) {
        result.errors.push(String(error.stack || error));
        finished = true;
        saveReport();
    }
}

window.onerror = (message, file, line, column, error) => fail(error || message + ' at ' + line);
window.onunhandledrejection = event => fail(event.reason);

function key(code, down) {
    canvas.dispatchEvent(new KeyboardEvent(down ? 'keydown' : 'keyup', {
        keyCode: code, which: code, bubbles: true
    }));
}

function tap(code) {
    key(code, true);
    setTimeout(() => key(code, false), 60);
}

function move(code) {
    if (direction === code) return;
    if (direction) key(direction, false);
    if (code) key(code, true);
    direction = code;
}

function startGame(now) {
    if (now - lastInput < 450) return;
    canvas.focus();
    for (const type of ['mousemove', 'mousedown', 'mouseup']) {
        canvas.dispatchEvent(new MouseEvent(type, {button: 0, clientX: 80, clientY: 80, bubbles: true}));
    }
    tap(32);
    lastInput = now;
}

function capture(label) {
    if (job.capture && !pendingImage && !screenshots.has(label)) pendingImage = label;
}

// The headless browser's virtual clock schedules timers, but does not reliably
// schedule animation frames. Read the canvas just after the game draws it.
window.requestAnimationFrame = callback => setTimeout(() => {
    if (finished) return;
    callback(performance.now());
    if (pendingImage) {
        const image = document.createElement('pre');
        image.id = 'capture-' + pendingImage;
        image.hidden = true;
        image.textContent = canvas.toDataURL('image/png');
        document.body.appendChild(image);
        screenshots.add(pendingImage);
        record('screenshot', pendingImage, ...tile(hero));
        pendingImage = null;
    }
}, job.period);

function snapshot(state) {
    const player = state.game.hero;
    return {
        spawn: tile(player),
        hp: player.life,
        holding: !!player.grabbedEnt,
        gold: player.permaItems.get(state.kinds.GoldKey) === true,
        silver: player.permaItems.get(state.kinds.SilverKey) === true,
        enemies: state.mobs.length,
        spikes: state.spikes.length,
        doors: state.doors.map(e => [e.cx, e.cy, e.isOpen]),
        items: state.items.map(e => [e.cx, e.cy, e.item._hx_name])
    };
}

function startAttempt(state, now) {
    const current = snapshot(state);
    if (!initial) {
        initial = current;
        result.initial = current;
        result.viewport = [canvas.width, canvas.height];
        startedAt = now;
        record('start', startName, ...current.spawn);
    } else {
        const restored = JSON.stringify(initial) === JSON.stringify(current);
        record('restart', awaitingRestart ? 'R' : 'automatic', ...current.spawn, restored);
        if (awaitingRestart) result.reset = restored;
        awaitingRestart = false;
    }
    if (++attempts > 3) return fail('Repeated deaths on this route');
    step = 0;
    hero = state.game.hero;
    startedAt = stepAt = now;
    move(0);
    for (const set of [openedDoors, guardStarts, guardsMoved, alarms, inventory]) set.clear();
    heldEntity = hero.grabbedEnt;
    hp = hero.life;
    for (const mob of state.mobs) {
        if (!mob.armor) guardStarts.set(mob, tile(mob).toString());
    }
}

function observe(state, now) {
    const objective = state.game.hud.objective;
    const hint = objective.visible ? objective.text : '';
    if (now - startedAt > 300 && hint !== lastHint) {
        record('objective', hint);
        lastHint = hint;
    }
    if (hero.life !== hp) {
        hp = hero.life;
        record('life', hp, ...tile(hero), step);
    }
    if (hero.grabbedEnt !== heldEntity) {
        heldEntity = hero.grabbedEnt;
        record('held', heldEntity?.item?._hx_name || (heldEntity ? 'guard' : 'empty'), ...tile(hero));
    }
    for (const mob of state.mobs) {
        if (!mob.armor && guardStarts.get(mob) !== tile(mob).toString()) guardsMoved.add(mob);
        // Compiled cooldown ID for Mob.triggerAlarm. Only used for diagnostics.
        if (mob.cd.fastCheck.h.hasOwnProperty(50331648) && !alarms.has(mob)) {
            alarms.add(mob);
            result.alarms.push([seconds(), mob.armor ? 'turret' : 'guard', ...tile(mob), ...tile(hero)]);
            if (!awaitingRestart && seconds() > 2) capture('encounter');
        }
    }
    for (const door of state.doors) {
        if (door.isOpen && !openedDoors.has(door)) {
            openedDoors.add(door);
            record('door', door.gold ? 'gold' : 'silver', ...tile(door));
        }
    }
    for (const type of ['SilverKey', 'GoldKey']) {
        if (!inventory.has(type) && hero.permaItems.get(state.kinds[type])) {
            inventory.add(type);
            record('key', type, ...tile(hero));
        }
    }
    const position = tile(hero).toString();
    if (result.visited.at(-1) !== position) result.visited.push(position);
    const x = (state.game.scroller.x + (hero.cx + hero.xr) * 16) * state.scale;
    const y = (state.game.scroller.y + (hero.cy + hero.yr) * 16) * state.scale;
    if (now - startedAt > 500 && (x < 0 || y < 0 || x > canvas.width || y > canvas.height)) {
        if (!result.outOfFrame) result.outOfFrame = [seconds(), ...tile(hero), x, y];
    }
    result.unmovedPatrols = [...guardStarts.keys()]
        .filter(mob => !guardsMoved.has(mob) && mob.patrolPts?.length > 1)
        .map(mob => guardStarts.get(mob));
    result.status = {
        time: seconds(), pos: tile(hero), step, to: job.path[step], life: hp,
        doors: openedDoors.size, guardsMoved: guardsMoved.size, guards: guardStarts.size,
        enemiesRemaining: state.mobs.length
    };
    if (++frames % 12 === 0) saveReport();
}

function transition(game, name, now) {
    if (!hero) return fail('Wrong starting level: ' + name);
    if (!enteredNext) {
        move(0);
        enteredNext = now;
        nextHero = game.hero;
        result.reached = name;
        result.duration = seconds();
        record('exit', name, step, job.path.length);
    }
    if (name !== expectedName || nextHero !== game.hero) return fail('Unexpected transition: ' + name);
    if (now - enteredNext > 1600) {
        if (step < job.path.length - 1) return fail('Reached exit before final waypoint');
        record('stable', name);
        if (job.follow?.[name]) {
            enteredNext = initial = hero = undefined;
            startName = name;
            const number = Number(name.slice(5));
            expectedName = number === 12 ? 'ending' : 'level' + (number + 1);
            job.path = job.follow[name];
            attempts = 0;
            return;
        }
        result.pass = true;
        saveReport();
        finished = true;
    }
}

function steer(state, now) {
    if (now - startedAt < 2100) return;
    capture(startName === 'level7' ? 'intermission' : 'spawn');
    if (job.restart && !pressedRestart && inventory.size) {
        pressedRestart = awaitingRestart = true;
        move(0);
        record('press R', ...tile(hero));
        tap(82);
        return;
    }
    if (awaitingRestart || now < actionAt) return;
    for (const [label, fraction] of capturePoints) {
        if (step >= job.path.length * fraction) capture(label);
    }
    const target = job.path[step];
    if (!target) return fail('Reached last waypoint without exiting');
    if (typeof target === 'string') {
        move(0);
        tap(target === 'drop' ? 8 : 32);
        actionAt = now + 250;
        stepAt = now;
        step++;
        return;
    }
    if (job.grab && !hero.grabbedEnt && now - lastInput > 240 &&
        state.mobs.some(mob => !mob.armor && !mob.destroyed && distance(mob, hero) < 1.8)) {
        tap(32);
        lastInput = now;
    }
    const dx = target[0] + 0.5 - hero.cx - hero.xr;
    const dy = target[1] + 0.5 - hero.cy - hero.yr;
    // Enemy hits can knock the player one or two tiles off the planned lane.
    // Steer back to it before trying to advance past the next wall.
    const previous = job.path[step - 1] || initial.spawn;
    if (previous[1] === target[1] && Math.abs(dy) > 0.55) move(dy > 0 ? 40 : 38);
    else if (Math.abs(dx) > 0.33) move(dx > 0 ? 39 : 37);
    else if (Math.abs(dy) > 0.33) move(dy > 0 ? 40 : 38);
    else {
        move(0);
        step++;
        stepAt = now;
    }
    if (now - stepAt > 18000) fail('Stalled at ' + tile(hero) + ' approaching ' + target);
}

function monitor() {
    const state = window.inspectGame?.();
    const game = state?.game;
    const now = performance.now();
    if (!game?.hero) return startGame(now);
    const name = game.level?.data?.name?.split('.')[0];
    if (name !== startName || enteredNext) return transition(game, name, now);
    if (hero !== game.hero) startAttempt(state, now);
    if (finished) return;
    observe(state, now);
    if (hero.life <= 0) move(0);
    else steer(state, now);
}

setInterval(() => {
    if (finished) return;
    try {
        monitor();
    } catch (error) {
        fail(error);
    }
}, 40);
