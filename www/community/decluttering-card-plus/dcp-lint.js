#!/usr/bin/env node
/*
 * decluttering-card-plus lint - check YAML-mode dashboards from a shell (idea 57).
 *
 *   node bin/dcp-lint.js lint dashboards/rooms.yaml [more files or directories]
 *   node bin/dcp-lint.js lint --format=github dashboards/     annotations for a PR
 *   node bin/dcp-lint.js lint --format=vscode dashboards/     problems for a VS Code task
 *   node bin/dcp-lint.js lint --format=json file.yaml          machine-readable
 *   node bin/dcp-lint.js lint --templates=shared/ dashboards/  templates borrowed from other files
 *   node bin/dcp-lint.js lint '--templates=/config/decluttering*.yaml' dashboards/
 *   node bin/dcp-lint.js lint --exit-zero dashboards/          findings never fail the run
 *
 * Run from a clone of the repo, or from the two files every GitHub release carries
 * (dcp-lint.js and cli-lint.cjs, downloaded into one folder). The card is not published to
 * npm, so there is no npx.
 *
 * Each finding points at the line and column of the key it is about: a problem inside a
 * template at the place in the template, not at a card that uses it. Variables read but not
 * declared are one finding each, at the place each is read.
 *
 * --format=vscode prints only the problem lines, with no summary; a note about !include goes
 * to stderr. --templates= names files, directories or file-name patterns whose templates count
 * as defined for every dashboard linted (from decluttering_templates_from or the library
 * dashboard); they are read, not linted. A pattern may hold * and ? in its file name only, and
 * reads the matching .yaml files in that one folder, not in the folders under it.
 *
 * Exit 0 when nothing is an error, 1 when something is (0 with --exit-zero), 2 when the command
 * itself could not run (no files, unreadable path). The checks are the template editor's own,
 * built into bin/cli-lint.cjs by rollup; this file only reads files and prints.
 */
const fs = require('fs');
const path = require('path');

const lib = require('./cli-lint.cjs');

const USAGE = `Usage: decluttering-card-plus lint [--format=text|github|vscode|json] [--exit-zero]
       [--templates=<file, directory or pattern>]... <file or directory>...

Checks YAML-mode dashboards for the problems the template editor would point out:
placeholders that cannot work, variables declared but never read, cards passing
variables their template never reads, templates that are used nowhere or do not
exist, extends: loops and deprecated templates still in use.

Without Home Assistant it cannot know which entities, areas or labels exist, so a
repeat that will match nothing is not reported. Files brought in with !include are
not followed; the summary says when one was met.

Each finding gives the line and column of the key it is about, inside the
template where it can, and each variable read but not declared is a finding of
its own at the place it is read.

Exit code 1 when anything is an error (a template that does not exist, an extends:
loop); warnings such as a misspelt step are printed with their line and exit 0.
Unreadable files and bad arguments exit 2.

A file that holds only templates, each top-level key a template's name (what
decluttering_templates: !include templates.yaml brings in), is checked template by
template. Nothing is said there about templates nothing uses: the cards are elsewhere.

--exit-zero keeps the exit code at 0 whatever is found; bad arguments and unreadable
files still exit 2. For a VS Code task, which reports a non-zero exit as a failure.

--templates=<file, directory or pattern> reads the templates defined in those .yaml
files and counts them as defined for every dashboard checked: the ones a dashboard
borrows through decluttering_templates_from or from the library dashboard, or that
decluttering_templates: !include brings in. Those files
are not checked themselves. Give it more than once for several places. A directory is
read with every folder under it. A pattern may use * (any characters) and ? (one
character) in the file name only: it reads the matching .yaml and .yml files in that
one folder, not in the folders under it, and skips names starting with a dot unless the
pattern does. Quote it in a shell: '--templates=/config/decluttering*.yaml'.

--format=vscode prints one file:line:column: level: message line per finding, for a
VS Code task's problem matcher, and nothing else: no summary, and the note about
!include goes to stderr.`;

/*
 * The .yaml files under a target. A target named on the command line that cannot be read
 * throws, and ends the run; something inside a directory that cannot - a link to nowhere, a
 * folder with no permission - is noted in `unreadable` and the rest of the directory is still read.
 */
function collect(target, out, unreadable, inside = false) {
  let stat;
  let names;
  try {
    stat = fs.statSync(target);
    if (stat.isDirectory()) names = fs.readdirSync(target).sort();
  } catch (err) {
    if (!inside) throw err;
    unreadable.push(`cannot read ${target}: ${err.message}`);
    return;
  }
  if (names) {
    for (const name of names) {
      if (name.startsWith('.')) continue;
      collect(path.join(target, name), out, unreadable, true);
    }
  } else if (/\.ya?ml$/i.test(target)) {
    out.push(target);
  }
}

/*
 * The .yaml files in one folder whose names match a --templates= pattern: * for any run of
 * characters, ? for one, in the file name only. Not the folders under it; a matching directory
 * is skipped. A dot-file only when the pattern starts with a dot. Throws when the folder cannot
 * be read.
 */
function expandPattern(target) {
  const dir = path.dirname(target);
  const name = path.basename(target);
  const source = name
    .replace(/[.+^${}()|[\]\\]/g, '\\$&')
    .replace(/\*/g, '[^/\\\\]*')
    .replace(/\?/g, '[^/\\\\]');
  const pattern = new RegExp(`^${source}$`);
  const found = [];
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    if (entry.name.startsWith('.') && !name.startsWith('.')) continue;
    if (!pattern.test(entry.name) || !/\.ya?ml$/i.test(entry.name)) continue;
    const file = path.join(dir, entry.name);
    // A link is followed: one to a file counts, one to a folder or to nowhere does not.
    let isFile = entry.isFile();
    if (entry.isSymbolicLink()) {
      try {
        isFile = fs.statSync(file).isFile();
      } catch {
        isFile = false;
      }
    }
    if (isFile) found.push(file);
  }
  return found.sort();
}

function main(argv) {
  const args = argv.slice(2);
  if (args[0] === 'lint') args.shift();
  let format = 'text';
  let exitZero = false;
  const targets = [];
  const templateTargets = [];
  for (const arg of args) {
    if (arg === '-h' || arg === '--help') {
      console.log(USAGE);
      return 0;
    }
    if (arg.startsWith('--format=')) {
      format = arg.slice('--format='.length);
      if (!['text', 'github', 'vscode', 'json'].includes(format)) {
        console.error(`unknown format "${format}"; use text, github, vscode or json`);
        return 2;
      }
    } else if (arg === '--exit-zero') {
      exitZero = true;
    } else if (arg.startsWith('--templates=')) {
      const target = arg.slice('--templates='.length);
      if (!target) {
        console.error(`--templates= needs a file or directory\n\n${USAGE}`);
        return 2;
      }
      if (/[*?]/.test(path.dirname(target))) {
        console.error(`--templates= allows * and ? only in the file name: ${target}`);
        return 2;
      }
      templateTargets.push(target);
    } else if (arg.startsWith('-')) {
      console.error(`unknown option ${arg}\n\n${USAGE}`);
      return 2;
    } else targets.push(arg);
  }
  if (!targets.length) {
    console.error(USAGE);
    return 2;
  }

  const unreadable = [];
  // The templates borrowed from other files, read first; a later file wins a name both define.
  const borrowed = {};
  for (const target of templateTargets) {
    const isPattern = /[*?]/.test(target);
    let found = [];
    try {
      if (isPattern) found = expandPattern(target);
      else collect(target, found, unreadable);
    } catch (err) {
      console.error(`cannot read ${isPattern ? path.dirname(target) : target}: ${err.message}`);
      return 2;
    }
    if (!found.length) {
      unreadable.forEach((line) => console.error(line));
      console.error(`no .yaml files found under --templates=${target}`);
      return 2;
    }
    for (const file of found) {
      try {
        Object.assign(borrowed, lib.templatesFromText(fs.readFileSync(file, 'utf8')));
      } catch (err) {
        unreadable.push(`cannot read ${file}: ${err.message}`);
      }
    }
  }

  const files = [];
  for (const target of targets) {
    try {
      collect(target, files, unreadable);
    } catch (err) {
      console.error(`cannot read ${target}: ${err.message}`);
      return 2;
    }
  }
  if (!files.length) {
    unreadable.forEach((line) => console.error(line));
    console.error('no .yaml files found');
    return 2;
  }

  const started = Date.now();
  const findings = [];
  const tagsMet = new Set();
  let checked = 0;
  let ignored = 0;
  for (const file of files) {
    let text;
    try {
      text = fs.readFileSync(file, 'utf8');
    } catch (err) {
      unreadable.push(`cannot read ${file}: ${err.message}`);
      continue;
    }
    checked += 1;
    const result = lib.lintText(text, file, borrowed);
    const { findings: found, tags } = result;
    findings.push(...found);
    ignored += result.ignored || 0;
    tags.forEach((tag) => tagsMet.add(tag));
  }

  const out = lib.formatFindings(findings, format);
  if (out) console.log(out);
  // A VS Code problem matcher wants the problem lines and nothing else (#597).
  if (format !== 'json' && format !== 'vscode') {
    console.log(
      (findings.length ? '\n' : '') + lib.summaryLine(lib.summarise(findings, checked, ignored), Date.now() - started),
    );
  }
  if (format !== 'json' && tagsMet.size) {
    const note = `not followed: ${[...tagsMet].join(', ')} - what they bring in was not checked`;
    if (format === 'vscode') console.error(note);
    else console.log(note);
  }
  // What could not be read is said last, on stderr, and makes the run a 2 whatever else was found.
  unreadable.forEach((line) => console.error(line));
  if (unreadable.length) return 2;
  return exitZero ? 0 : lib.exitCodeFor(findings);
}

process.exitCode = main(process.argv);
