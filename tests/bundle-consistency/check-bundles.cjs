'use strict';
// Delivery gate: the offline optical engine must be byte-consistent across every place
// it is shipped. The embedded block in app/index.html is what the browser actually runs;
// the source bundle is what build-browser.cjs emits; the legacy mirror is kept in sync.
// A CRLF copy silently diverging here once shipped and was only caught by a manual probe,
// so this check is part of CI rather than a convention.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const root = path.resolve(__dirname, '../..');
const read = f => fs.readFileSync(path.join(root, f));
const sha = b => crypto.createHash('sha256').update(b).digest('hex');
const normalize = b => Buffer.from(b.toString('utf8').replace(/\r\n/g, '\n'), 'utf8');

const failures = [];
const notes = [];

const html = read('app/index.html').toString('utf8');
const tag = '<script id="optical-engine">';
const start = html.indexOf(tag);
const end = start < 0 ? -1 : html.indexOf('</script>', start);
if (start < 0 || end < 0) {
  failures.push('app/index.html: missing <script id="optical-engine"> block');
}
const embedded = start < 0 ? '' : normalize(Buffer.from(html.slice(start + tag.length, end), 'utf8'));

const sourceBundle = read('app/optical-engine-source/browser/optical-browser.js');
const sourceBundleN = normalize(sourceBundle);
const mirror = read('app/optical-browser.js');
const mirrorN = normalize(mirror);

if (embedded.length && embedded.toString('utf8').trim() !== sourceBundleN.toString('utf8').trim()) {
  failures.push('embedded optical block differs from app/optical-engine-source/browser/optical-browser.js');
}
if (mirrorN.toString('utf8').trim() !== sourceBundleN.toString('utf8').trim()) {
  failures.push('app/optical-browser.js differs from app/optical-engine-source/browser/optical-browser.js');
}

const provenance = JSON.parse(read('app/optical-engine-source/browser/bundle-provenance.json').toString('utf8'));
const actualSha = sha(sourceBundleN);
if (provenance.bundleSha256 !== actualSha) {
  failures.push(`bundle-provenance.bundleSha256 ${provenance.bundleSha256} != bundle ${actualSha}`);
}
if (provenance.bundleBytes !== sourceBundleN.length) {
  failures.push(`bundle-provenance.bundleBytes ${provenance.bundleBytes} != ${sourceBundleN.length}`);
}
if (!sourceBundleN.toString('utf8').includes('const VERSION=\'' + provenance.engineVersion + '\'')) {
  failures.push('bundle-provenance.engineVersion does not match the bundle VERSION');
}

const assetProvenance = JSON.parse(read('app/optical-engine-source/provenance.json').toString('utf8'));
if (provenance.assetsSha256 !== assetProvenance.assetsSha256) {
  failures.push('bundle-provenance.assetsSha256 differs from optical-engine-source/provenance.json');
}
if (provenance.assetCount !== assetProvenance.count) {
  failures.push(`bundle-provenance.assetCount ${provenance.assetCount} != provenance.count ${assetProvenance.count}`);
}
const assets = JSON.parse(read('app/optical-engine-source/assets.json').toString('utf8'));
const assetCount = Object.keys(assets).length;
if (assetProvenance.count !== assetCount) {
  failures.push(`provenance.count ${assetProvenance.count} != assets.json entries ${assetCount}`);
}
const assetsSha = sha(normalize(read('app/optical-engine-source/assets.json')));
if (assetProvenance.assetsSha256 !== assetsSha) {
  failures.push(`provenance.assetsSha256 ${assetProvenance.assetsSha256} != assets.json ${assetsSha}`);
}

// Downloads must stay offline: no network calls and no <text> fallback inside a "ready" render.
for (const marker of ['fetch(', 'XMLHttpRequest', 'import(']) {
  if (sourceBundleN.toString('utf8').includes(marker)) failures.push(`bundle contains network/dynamic load marker: ${marker}`);
}

notes.push(`embedded bytes=${embedded.length} bundle bytes=${sourceBundleN.length} assets=${assetCount} engine=${provenance.engineVersion}`);

if (failures.length) {
  console.error('Optical bundle consistency failed:');
  for (const f of failures) console.error(' - ' + f);
  process.exitCode = 1;
} else {
  console.log('Optical bundle consistency passed. ' + notes.join('; '));
}
