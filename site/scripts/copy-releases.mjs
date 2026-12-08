import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { mkdirSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../../', import.meta.url));
const publicDir = join(root, 'site/public');
const manifest = JSON.parse(readFileSync(join(root, 'spec/releases.json'), 'utf8'));
const roots = ['spec/specification.md', 'schemas', 'conformance/cases', 'conformance/traces'];
const artefact = /^(spec\/specification\.md|schemas\/[^/]+\.schema\.json|conformance\/(cases|traces)\/.+)$/;

function git(...args) {
  return execFileSync('git', args, { cwd: root, maxBuffer: 16 * 1024 * 1024 });
}

function files(path) {
  const entries = readdirSync(join(root, path), { withFileTypes: true });
  return entries.flatMap((entry) => {
    const child = `${path}/${entry.name}`;
    return entry.isDirectory() ? files(child) : [child];
  });
}

function archive({ commit, tag }, version) {
  if (!commit && version !== manifest.current) commit = `refs/tags/${tag}`;
  const paths = commit
    ? git('ls-tree', '-r', '--name-only', '-z', commit, '--', ...roots).toString('utf8').split('\0')
    : [roots[0], ...roots.slice(1).flatMap(files)];
  return paths.filter((path) => artefact.test(path)).sort().map((path) => [
    path, commit ? git('show', `${commit}:${path}`) : readFileSync(join(root, path)),
  ]);
}

function digest(entries) {
  const hash = createHash('sha256');
  for (const [path, bytes] of entries) {
    hash.update(`${path}\0${bytes.length}\0`).update(bytes);
  }
  return hash.digest('hex');
}

function destination(version, path) {
  if (path === roots[0]) return `specification/${version}/specification.md`;
  return path.replace(/^(schemas|conformance)\//, `$1/${version}/`);
}

const versions = Object.entries(manifest.releases);
if (!manifest.releases[manifest.current]) throw new Error('The current release is missing from the manifest');
const contents = versions.map(([version, release]) => {
  const entries = archive(release, version);
  const sha256 = digest(entries);
  if (process.argv.includes('--hash')) {
    console.log(`${version} ${sha256}`);
  } else if (!release.commit && sha256 !== release.sha256) {
    throw new Error(`${version} contents changed: expected ${release.sha256}, got ${sha256}`);
  }
  const outputs = entries.map(([path, bytes]) => {
    const relative = destination(version, path);
    if (path.startsWith('schemas/') && JSON.parse(bytes).$id !== `https://agentcourses.io/${relative}`) {
      throw new Error(`${path} in ${version} has the wrong $id`);
    }
    return [relative, bytes];
  });
  return { version, sha256, outputs };
});

if (!process.argv.includes('--hash')) {
  for (const name of ['schemas', 'conformance', 'specification']) {
    rmSync(join(publicDir, name), { recursive: true, force: true });
  }
  for (const { version, sha256, outputs } of contents) {
    for (const [relative, bytes] of outputs) {
      const target = join(publicDir, relative);
      mkdirSync(dirname(target), { recursive: true });
      writeFileSync(target, bytes);
    }
    writeFileSync(join(publicDir, 'conformance', version, 'index.json'), JSON.stringify({
      version, sha256, files: outputs.map(([relative]) => `/${relative}`),
    }, null, 2) + '\n');
    console.log(`Published ${version}: ${outputs.length} files`);
  }
}
