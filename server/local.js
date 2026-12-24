/* Vela on this computer: starts the private database in server/data/pg, then the server. */
const path = require('node:path');
const own = process.env.DATABASE_URL ? null : require('./local-db.js').startDb(path.join(__dirname, 'data', 'pg'), +(process.env.PG_PORT || 8773));
if (own) process.env.DATABASE_URL = own.url;
require('./server.js').start().then(stop => { for (const e of ['SIGINT', 'SIGTERM']) process.on(e, () => { stop(); own?.stop(); process.exit(0); }); }, e => { console.error(e.message); own?.stop(); process.exit(1); });
