/* Runs on Vercel before each release: puts the pictures and scripts where its network serves them, and creates any missing tables. */
const fs = require('node:fs'), path = require('node:path'), root = path.join(__dirname, '..'), to = path.join(root, 'public');
for (const [d, ext] of [['img', /\.(jpg|webp)$/], ['app', /\.(js|png|webmanifest)$/], ['voice', /\.(bin|json)$/]]) { fs.mkdirSync(path.join(to, d), { recursive: true }); for (const f of fs.readdirSync(path.join(root, d)).filter(f => ext.test(f))) fs.copyFileSync(path.join(root, d, f), path.join(to, d, f)); }
fs.copyFileSync(path.join(root, 'app/sw.js'), path.join(to, 'sw.js')); // at the top, or it could not look after the whole site
const { setup, close } = require('./db.js'); setup().then(close).then(() => console.log('Files and tables are ready. Database:', new URL(process.env.DATABASE_URL).hostname.replace(/^[^.]+\./, '')), e => { console.error('Could not prepare the database:', e.message); process.exit(1); });
