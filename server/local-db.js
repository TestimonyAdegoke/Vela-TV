/* A private Postgres for developing and testing, run from the Postgres already installed on this computer.
   It has its own folder and port and never touches other databases. Only this computer can reach it. */
const fs = require('node:fs'), path = require('node:path'), { execFileSync, spawnSync } = require('node:child_process');
const bin = () => {
  const all = [process.env.PG_BIN]; for (const root of ['C:/Program Files/PostgreSQL', '/usr/lib/postgresql', '/Library/PostgreSQL']) try { for (const v of fs.readdirSync(root).filter(x => /^\d+$/.test(x)).sort((a, b) => b - a)) all.push(path.join(root, v, 'bin')); } catch { }
  const d = all.find(x => x && ['pg_ctl', 'pg_ctl.exe'].some(f => fs.existsSync(path.join(x, f)))); if (!d) throw new Error('Install Postgres 15 or newer, or set PG_BIN to its bin folder.'); return f => path.join(d, f);
};
function startDb(dir, port) {
  const b = bin(), quiet = { stdio: 'ignore', windowsHide: true };
  if (!fs.existsSync(path.join(dir, 'PG_VERSION'))) { fs.mkdirSync(dir, { recursive: true }); execFileSync(b('initdb'), ['-D', dir, '-U', 'vela', '-A', 'trust', '-E', 'UTF8', '--no-locale', '--no-sync'], quiet); }
  if (spawnSync(b('pg_ctl'), ['-D', dir, 'status'], quiet).status !== 0) execFileSync(b('pg_ctl'), ['-D', dir, '-w', '-l', path.join(dir, 'log.txt'), '-o', `-p ${port} -c listen_addresses=127.0.0.1`, 'start'], quiet);
  return { url: `postgres://vela@127.0.0.1:${port}/postgres`, stop: () => spawnSync(b('pg_ctl'), ['-D', dir, '-m', 'fast', '-w', 'stop'], quiet) };
}
module.exports = { startDb };
