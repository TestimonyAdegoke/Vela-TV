/* The database: Postgres, reached through DATABASE_URL. Neon in production, a private local one while developing. */
const { Pool, types } = require('pg');
types.setTypeParser(20, Number); // times and counters fit safely in a JavaScript number

const SCHEMA = `
CREATE TABLE IF NOT EXISTS accounts(id TEXT PRIMARY KEY, email TEXT UNIQUE NOT NULL, pw TEXT NOT NULL, pin TEXT NOT NULL,
  pinbad INT NOT NULL DEFAULT 0, pinuntil BIGINT NOT NULL DEFAULT 0, tz TEXT NOT NULL, plan TEXT NOT NULL,
  rev BIGINT NOT NULL DEFAULT 1, doc JSON NOT NULL, created BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions(id TEXT PRIMARY KEY, hash TEXT UNIQUE NOT NULL, account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE,
  kind TEXT NOT NULL, name TEXT NOT NULL, created BIGINT NOT NULL, seen BIGINT NOT NULL, expires BIGINT NOT NULL, unlocked BIGINT NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS sessions_account ON sessions(account, kind);
CREATE TABLE IF NOT EXISTS pairings(secret TEXT PRIMARY KEY, code TEXT UNIQUE NOT NULL, account TEXT REFERENCES accounts(id) ON DELETE CASCADE, name TEXT, expires BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS applied(session TEXT NOT NULL REFERENCES sessions(id) ON DELETE CASCADE, gid TEXT NOT NULL, at BIGINT NOT NULL, PRIMARY KEY(session, gid));
CREATE TABLE IF NOT EXISTS photos(account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, who TEXT NOT NULL, id TEXT NOT NULL, data BYTEA NOT NULL, PRIMARY KEY(account, who));
CREATE TABLE IF NOT EXISTS frames(account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, id TEXT NOT NULL, data BYTEA NOT NULL, thumb BYTEA NOT NULL, PRIMARY KEY(account, id));
CREATE TABLE IF NOT EXISTS havens(account TEXT PRIMARY KEY REFERENCES accounts(id) ON DELETE CASCADE, token TEXT NOT NULL, board JSON NOT NULL, people JSON NOT NULL,
  v BIGINT NOT NULL, checked BIGINT NOT NULL, good BIGINT NOT NULL, asof BIGINT NOT NULL, lost BOOLEAN NOT NULL DEFAULT FALSE);
CREATE TABLE IF NOT EXISTS haven_time(account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, entry TEXT NOT NULL, kid TEXT NOT NULL, minutes INT NOT NULL, day TEXT NOT NULL, PRIMARY KEY(account, entry));
ALTER TABLE accounts ADD COLUMN IF NOT EXISTS wv BIGINT NOT NULL DEFAULT 0;
CREATE TABLE IF NOT EXISTS watched(account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, id TEXT NOT NULL, kid TEXT NOT NULL, at BIGINT NOT NULL, secs INT NOT NULL,
  app TEXT NOT NULL, t TEXT NOT NULL, c TEXT NOT NULL, held BOOLEAN NOT NULL, PRIMARY KEY(account, id));
CREATE INDEX IF NOT EXISTS watched_at ON watched(account, at);
CREATE TABLE IF NOT EXISTS remarks(id TEXT PRIMARY KEY, account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, t TEXT NOT NULL, c TEXT NOT NULL, app TEXT NOT NULL,
  who TEXT NOT NULL, tag TEXT NOT NULL, text TEXT NOT NULL, at BIGINT NOT NULL);
CREATE INDEX IF NOT EXISTS remarks_account ON remarks(account, at);
CREATE TABLE IF NOT EXISTS remark_seen(account TEXT NOT NULL REFERENCES accounts(id) ON DELETE CASCADE, who TEXT NOT NULL, at BIGINT NOT NULL, PRIMARY KEY(account, who));
CREATE TABLE IF NOT EXISTS secrets(name TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS pushes(session TEXT PRIMARY KEY REFERENCES sessions(id) ON DELETE CASCADE, account TEXT NOT NULL, endpoint TEXT UNIQUE NOT NULL,
  p256dh TEXT NOT NULL, auth TEXT NOT NULL, who TEXT NOT NULL, kinds TEXT NOT NULL);
CREATE INDEX IF NOT EXISTS pushes_account ON pushes(account);
CREATE TABLE IF NOT EXISTS limits(key TEXT PRIMARY KEY, n INT NOT NULL, ends BIGINT NOT NULL);`;

// The record is JSON, not JSONB: devices compare records as text, so the order of fields must survive.
let pool;
const open = () => {
  if (pool) return pool; if (!process.env.DATABASE_URL) throw new Error('DATABASE_URL is not set.');
  pool = new Pool({ connectionString: process.env.DATABASE_URL, max: 5, idleTimeoutMillis: 5000, connectionTimeoutMillis: 10000 });
  pool.on('error', e => console.error('database connection dropped:', e.message)); return pool; // the next request opens a new one
};
// Each returns rows. "one" returns the first row or undefined.
const wrap = c => { const all = async (s, ...v) => (await c.query(s, v)).rows; return { all, one: async (s, ...v) => (await all(s, ...v))[0], run: async (s, ...v) => (await c.query(s, v)).rowCount }; };
const db = { all: (...a) => wrap(open()).all(...a), one: (...a) => wrap(open()).one(...a), run: (...a) => wrap(open()).run(...a) };
/* Everything inside happens, or none of it does. */
async function tx(f) {
  const c = await open().connect(); let broken;
  try { await c.query('BEGIN'); const r = await f(wrap(c)); await c.query('COMMIT'); return r; }
  catch (e) { try { await c.query('ROLLBACK'); } catch (x) { broken = x; } throw e; }
  finally { c.release(broken); }
}
// The lock stops two deployments from creating the tables at the same moment.
const setup = () => tx(async t => { await t.run('SELECT pg_advisory_xact_lock(7301)'); await t.run(SCHEMA); });
module.exports = { db, tx, setup, close: () => pool?.end() };
