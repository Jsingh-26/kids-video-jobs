const fs = require('fs'), K = require('./kit.js'); const { createCanvas } = K, c = createCanvas(1920, 1080), g = c.getContext('2d');
K.ground(g); [0, .5, 1].forEach((e, i) => K.face(g, 380 + i * 640, 470, 42, { e })); fs.writeFileSync('sheets/face.png', c.toBuffer('image/png'));
K.ground(g); const P = [['reach', 0, 1], ['open', -8, 1], ['pinch', 10, 1], ['grant', 20, 1], ['hold', 0, -1], ['curl', 0, 1]];
P.forEach(([n, a, fy], i) => { K.hand(g, 430 + (i % 3) * 640, 280 + (i / 3 | 0) * 520, 170, { pose: n, ang: a, fy, arm: n == 'hold' ? [420, 130] : [420, -60], god: n == 'grant', sleeve: n == 'grant' ? [K.C.verd, K.C.verdD, '150,214,190'] : [K.C.tyr, K.C.tyrD, '214,150,196'] }); });
fs.writeFileSync('sheets/hand.png', c.toBuffer('image/png'));
