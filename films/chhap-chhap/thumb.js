// The thumbnail: one full-size frame with the title card on top.  node thumb.js <t> -> out/thumb/t<t>.png
globalThis.FORCE_TITLE = 1;
process.env.SCALE = '1';
process.argv = [process.argv[0], 'noderender.js', 'stills', 'out/thumb', ...process.argv.slice(2)];
require('./noderender.js');
